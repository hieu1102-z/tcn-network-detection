"""Inference architecture copied faithfully from the two TCN notebooks.

Kept here so running the demo never imports or writes into notebooks/src.
"""
import torch
from torch import nn
from torch.nn import functional as F


class CausalConv1d(nn.Module):
    def __init__(self, channels, kernel, dilation):
        super().__init__()
        self.left_padding = (kernel - 1) * dilation
        self.conv = nn.Conv1d(channels, channels, kernel, dilation=dilation)

    def forward(self, x):
        return self.conv(F.pad(x, (self.left_padding, 0)))


class ResidualBlock(nn.Module):
    def __init__(self, channels, kernel, dilation, dropout):
        super().__init__()
        self.conv1 = CausalConv1d(channels, kernel, dilation)
        self.conv2 = CausalConv1d(channels, kernel, dilation)
        self.dropout = nn.Dropout(dropout)

    def forward(self, x, mask):
        valid = mask.unsqueeze(1)
        z = self.dropout(F.relu(self.conv1(x))).masked_fill(~valid, 0)
        z = self.dropout(F.relu(self.conv2(z))).masked_fill(~valid, 0)
        return F.relu(x + z).masked_fill(~valid, 0)


class FlowTCN(nn.Module):
    def __init__(self, features, classes, channels, kernel, dilations, dropout, readout):
        super().__init__()
        if readout not in ("last", "attention_last"):
            raise ValueError("Readout không hợp lệ.")
        self.readout = readout
        self.projection = nn.Conv1d(features, channels, 1)
        self.blocks = nn.ModuleList([ResidualBlock(channels, kernel, d, dropout) for d in dilations])
        if readout == "attention_last":
            self.attention = nn.Sequential(nn.Conv1d(channels, channels, 1), nn.Tanh(), nn.Conv1d(channels, 1, 1))
        self.head = nn.Linear(channels * (2 if readout == "attention_last" else 1), classes)

    def encode(self, x, mask):
        if x.ndim != 3 or mask.shape != (x.shape[0], x.shape[2]) or mask.dtype != torch.bool:
            raise ValueError("Cần X[B,F,L] và mask boolean[B,L].")
        if not mask[:, -1].all() or torch.any(mask[:, :-1] & ~mask[:, 1:]):
            raise ValueError("Mask phải là left-padding và target cuối phải hợp lệ.")
        valid = mask.unsqueeze(1)
        h = self.projection(x.masked_fill(~valid, 0)).masked_fill(~valid, 0)
        for block in self.blocks:
            h = block(h, mask)
        return h

    def forward(self, x, mask, return_attention=False):
        h = self.encode(x, mask)
        last = h[:, :, -1]
        weights = None
        if self.readout == "attention_last":
            scores = self.attention(h).squeeze(1).masked_fill(~mask, float("-inf"))
            weights = scores.softmax(dim=1)
            pooled = (h * weights.unsqueeze(1)).sum(dim=2)
            last = torch.cat((pooled, last), dim=1)
        logits = self.head(last)
        return (logits, weights) if return_attention else logits
