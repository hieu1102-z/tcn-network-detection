# Dọn file tạm Git khi thiếu dung lượng

Script: `scripts/clean-git-temp.ps1`. Chạy bằng PowerShell từ thư mục gốc dự án.

## Xem trước

```powershell
.\scripts\clean-git-temp.ps1
```

Mặc định chỉ liệt kê file `tmp_obj_*` không được ghi trong ít nhất 24 giờ, kèm dung lượng có thể thu hồi. Không thay đổi file.

## Xóa file tạm cũ

Hoàn tất commit, push và snapshot; tạm dừng ứng dụng có thể tạo snapshot Git trong suốt lúc dọn. Script kiểm tra tiến trình Git và khóa file nhưng không thể bảo đảm phát hiện mọi công cụ ghi Git hoặc ngăn một tiến trình mới khởi động.

```powershell
# Xem danh sách với ngưỡng 1 giờ
.\scripts\clean-git-temp.ps1 -MinAgeHours 1

# Mô phỏng xóa
.\scripts\clean-git-temp.ps1 -MinAgeHours 1 -Delete -WhatIf

# Thực hiện xóa sau khi kiểm tra
.\scripts\clean-git-temp.ps1 -MinAgeHours 1 -Delete
```

`-MinAgeHours 0` không lọc tuổi file, chỉ dùng khi đã xác minh tất cả file tạm đều thuộc thao tác đã dừng. File mới không có nghĩa là file rác; không tự xóa khi Git đang làm việc.

## Phạm vi và quyền truy cập

- Chỉ xóa file `.git/objects/<hai ký tự hex>/tmp_obj_*` đủ tuổi.
- Không xóa object tên hash, pack, refs, lịch sử, raw dataset, SQLite EDA hoặc báo cáo.
- Không đi vào symlink/junction; không hỗ trợ checkout có `.git` dạng file như linked worktree.
- Dùng `-Force` để xử lý ReadOnly; không tự sửa ACL, chiếm quyền sở hữu hoặc nâng quyền.
- Nếu file đang bị khóa hoặc không có quyền xóa, bỏ qua và báo lỗi; exit code 1 khi có lỗi/bị chặn, 0 khi hoàn tất hoặc chỉ xem trước.
- Nếu bị từ chối quyền, thử PowerShell ngoài ứng dụng; chỉ dùng Run as administrator khi cần. Không sửa quyền toàn bộ `.git` một cách tự động.

Chỉ định checkout khác bằng đường dẫn rõ ràng:

```powershell
.\scripts\clean-git-temp.ps1 -RepoPath 'D:\_Code\ATTT\tcn-network-detection'
```

## Kiểm tra sau khi dọn

```powershell
git count-objects -vH
git fsck --full
```

`dangling object` không tự đồng nghĩa Git bị hỏng. Script không thực hiện `git prune`, không xóa `.git`, không sửa lịch sử và không tự chạy định kỳ. Nó chỉ dọn phần tồn đọng; cần tìm nguyên nhân nếu file tạm tiếp tục tăng.
