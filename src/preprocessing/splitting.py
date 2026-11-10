"""Whole-group stratification using each group's actual label histogram."""

from collections import Counter
from contextlib import closing

import numpy as np

from .common import SPLITS


def batches(db, query, size, parameters=()):
    with closing(db.execute(query, parameters)) as cursor:
        while rows := cursor.fetchmany(size):
            yield rows


def histogram(db, group, label_index):
    return {label_index[label]: count for label, count in db.execute(
        "SELECT canonical,row_count FROM group_labels WHERE group_pk=?", (group,))}


def assign_and_select(db, args, spec, check):
    label_index = {label: index for index, label in enumerate(spec.labels)}
    totals = np.zeros(len(spec.labels), dtype=np.int64)
    group_totals = np.zeros(len(spec.labels), dtype=np.int64)
    for label, rows, groups in db.execute("SELECT canonical,SUM(row_count),COUNT(*) FROM group_labels GROUP BY canonical"):
        totals[label_index[label]], group_totals[label_index[label]] = rows, groups
    active = [index for index, count in enumerate(group_totals) if count]
    if not active:
        raise ValueError("No training groups remain after cleaning.")
    rare = {index for index in active if group_totals[index] < 3}
    if rare and args.rare_class_policy == "error":
        description = ", ".join(f"{spec.labels[index]}: only {group_totals[index]} eligible groups" for index in sorted(rare))
        raise ValueError(description + "; three splits impossible. Use --rare-class-policy train-only explicitly for a limited track.")
    policies = {label: ("absent_after_cleaning" if not group_totals[index] else
                        "train_only_insufficient_groups" if index in rare else "three_split_group_stratification")
                for index, label in enumerate(spec.labels)}

    # Rarest labels first. No dataset-sized Python group list is allocated.
    for batch in batches(db, "SELECT group_pk FROM groups ORDER BY group_pk", args.chunksize):
        check()
        priorities = []
        for (group,) in batch:
            hist = histogram(db, group, label_index)
            priority = 0 if rare.intersection(hist) else min(int(group_totals[index]) for index in hist)
            priorities.append((priority, group))
        with db:
            db.executemany("UPDATE groups SET priority=? WHERE group_pk=?", priorities)
    check()
    db.execute("CREATE INDEX groups_order ON groups(priority,row_count DESC,tie,fingerprint,guard)")
    db.commit()

    row_counts = np.zeros((len(spec.labels), 3), dtype=np.int64)
    group_counts = np.zeros_like(row_counts)
    remaining = group_totals.copy()
    ratios = np.asarray(args.ratios, dtype=float)
    query = "SELECT group_pk FROM groups ORDER BY priority,row_count DESC,tie,fingerprint,guard"
    for batch in batches(db, query, args.chunksize):
        check()
        updates = []
        for (group,) in batch:
            hist = histogram(db, group, label_index)
            candidates = [0] if rare.intersection(hist) else range(3)
            feasible = []
            for split in candidates:
                cost = 0.0
                for index, size in hist.items():
                    after = group_counts[index].copy()
                    after[split] += 1
                    if index not in rare and np.count_nonzero(after == 0) > remaining[index] - 1:
                        break
                    row_step = size / totals[index]
                    group_step = 1 / group_totals[index]
                    cost += (2 * (row_counts[index, split] / totals[index] - ratios[split]) * row_step + row_step**2
                             + 2 * (group_counts[index, split] / group_totals[index] - ratios[split]) * group_step + group_step**2)
                else:
                    feasible.append((float(cost), split))
            if not feasible:
                labels = ", ".join(spec.labels[index] for index in hist)
                raise ValueError(f"Whole-group coverage constraints cannot be met by this greedy split ({labels}). "
                                 "Shared groups/forced train-only groups can make three-way coverage infeasible; revise the protocol before training.")
            split = min(feasible)[1]
            for index, size in hist.items():
                row_counts[index, split] += size
                group_counts[index, split] += 1
                remaining[index] -= 1
            updates.append((SPLITS[split], group))
        with db:
            db.executemany("UPDATE groups SET split=? WHERE group_pk=?", updates)
    for index in active:
        if remaining[index] or row_counts[index].sum() != totals[index] or (index not in rare and not group_counts[index].all()):
            raise ValueError(f"Split coverage/count failure: {spec.labels[index]}")
        print(f"{spec.labels[index]}: split rows={row_counts[index].tolist()}, groups={group_counts[index].tolist()}", flush=True)

    train_counts = {spec.labels[index]: int(row_counts[index, 0]) for index in active}
    if args.train_budget == "all":
        check()
        with db:
            db.execute("UPDATE groups SET training_selected=1 WHERE split='train'")
        return policies, dict(train_counts), Counter(train_counts)
    if args.train_budget < len(train_counts):
        raise ValueError("--train-budget is smaller than the number of observed train classes.")
    quotas = {label: 0 for label in train_counts}
    remaining_budget = min(args.train_budget, sum(train_counts.values()))
    while remaining_budget:
        available = [label for label in spec.labels if label in quotas and quotas[label] < train_counts[label]]
        increment = max(1, remaining_budget // len(available))
        for label in available:
            amount = min(increment, remaining_budget, train_counts[label] - quotas[label])
            quotas[label] += amount
            remaining_budget -= amount
    selected = Counter()
    # Selecting a mixed-label group adds ALL of its real label counts, once.
    for label in sorted(train_counts, key=lambda label: (train_counts[label], label_index[label])):
        if selected[label] >= quotas[label]:
            continue
        query = """SELECT g.group_pk FROM group_labels l JOIN groups g USING(group_pk)
                   WHERE l.canonical=? AND g.split='train' AND g.training_selected=0
                   ORDER BY g.tie,g.fingerprint,g.guard"""
        for batch in batches(db, query, args.chunksize, (label,)):
            check()
            updates = []
            for (group,) in batch:
                if selected[label] >= quotas[label]:
                    break
                selected.update({spec.labels[index]: size for index, size in histogram(db, group, label_index).items()})
                updates.append((group,))
            with db:
                db.executemany("UPDATE groups SET training_selected=1 WHERE group_pk=?", updates)
            if selected[label] >= quotas[label]:
                break
    return policies, quotas, selected
