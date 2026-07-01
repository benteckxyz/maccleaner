# MacCleaner CLI Tool

Một công cụ dòng lệnh (CLI) siêu toàn diện được viết bằng Python giúp quét và dọn dẹp bộ nhớ đệm (cache), tệp log rác, tệp tin dung lượng lớn và giải phóng dung lượng đĩa cứng trên hệ điều hành macOS.

## ✨ Tính năng chính

- **Dọn dẹp Caches & Logs hệ thống**: Chrome, Firefox, Safari, Logs ứng dụng, iCloud cache, QuickLook cache,...
- **Dọn dẹp ứng dụng mạng xã hội**: Giải phóng cache cực lớn của **Telegram, Slack, Discord**.
- **Dọn dẹp công cụ đa phương tiện**: Hỗ trợ dọn dẹp cache của **CapCut** (App cache, Media cache) và **Adobe Media Cache** (Premiere Pro, After Effects), **Spotify**.
- **Hỗ trợ dọn dẹp Docker**: Tự động phát hiện dung lượng nhàn rỗi trong Docker Daemon và chạy dọn dẹp thông minh thông qua lệnh `docker system prune` và `docker builder prune`.
- **Dọn dẹp Workspace lập trình**: Quét sâu và xóa các thư mục `node_modules`, `dist`, `build`, `.next`, `.turbo`, `target`... của các dự án cũ đã lâu không chạy.
- **Phát hiện tệp tin lớn**: Tìm kiếm các tệp tin có dung lượng trên 150MB trong thư mục cá nhân.
- **An toàn tuyệt đối**: Hiển thị bảng kê STT rõ ràng trực quan, cho phép người dùng tự lựa chọn dọn dẹp từng phần hoặc tất cả, và chỉ xóa sau khi nhận được xác nhận `y/N` rõ ràng.

---

## 🚀 Hướng dẫn cài đặt & sử dụng

### 1. Tải về và cài đặt quyền thực thi

Bạn chỉ cần nhân bản thư mục này hoặc tải tệp `maccleaner.py` về, sau đó chạy lệnh sau trong Terminal để cấp quyền chạy:

```bash
chmod +x maccleaner.py
```

### 2. Khởi chạy công cụ

Chạy tập lệnh bằng Python 3:

```bash
./maccleaner.py
```

### 3. Cách lựa chọn dọn dẹp trên menu

Sau khi quét xong, công cụ hiển thị danh sách dạng bảng đi kèm số thứ tự (STT):
- Nhập số thứ tự riêng lẻ để chọn mục cần xóa (Ví dụ: `1,3,5` để chọn mục 1, 3, 5).
- Nhập khoảng số thứ tự (Ví dụ: `1-5` để chọn từ mục 1 đến mục 5).
- Nhập `all` để chọn dọn dẹp tất cả các mục đã tìm thấy.
- Nhập `q` để thoát mà không thực hiện xóa bất kỳ tệp tin nào.

---

## 🛡️ Giấy phép & Bản quyền

Dự án được phân phối dưới giấy phép MIT. Xem tệp `LICENSE` để biết thêm chi tiết.
