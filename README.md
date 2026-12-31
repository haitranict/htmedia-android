# HTMedia (Android) — ReVanced builder

Build APK **HTMedia** (YouTube đã vá: chặn quảng cáo, phát nền, SponsorBlock, tải video…) bằng GitHub Actions.
Dựa trên ReVanced chính thức (GPLv3).

## Chuẩn bị (1 lần)
1. **APK YouTube đúng phiên bản.** Chạy build lần đầu một lần để xem log bước *"In danh sách patch & phiên bản YouTube hỗ trợ"* — nó in ra phiên bản YouTube mà patches hỗ trợ. Lên **APKMirror** tải đúng phiên bản đó (bản `nodpi`, `arm64-v8a`).
2. Đưa APK cho workflow bằng **một trong hai cách**:
   - **Cách A (khuyên dùng):** tạo một Release tag `base`, upload file đặt tên đúng `youtube.apk`.
   - **Cách B:** để link tải trực tiếp vào ô `apk_url` khi chạy workflow.

## Build
- Vào tab **Actions → Build HTMedia (Android) → Run workflow**.
- Điền `app_name` (mặc định HTMedia), `package_name`, và `apk_url` nếu dùng cách B.
- Build xong, tải **HTMedia-APK** ở phần Artifacts.

## Ký cố định (để update không mất dữ liệu app)
Lần đầu CLI tự tạo keystore (artifact `keystore-GIU-KY`). **Tải về giữ kỹ.** Để các lần sau ký cùng keystore:
1. `base64 -w0 htmedia.keystore` → copy chuỗi.
2. Vào Settings → Secrets → Actions, thêm:
   - `KEYSTORE_B64` = chuỗi base64 ở trên
   - `KEYSTORE_PASSWORD` = mật khẩu keystore (mặc định CLI dùng `ReVanced`)

## Cài & đăng nhập
- Bật **Cài từ nguồn không xác định**, mở file `HTMedia.apk` để cài.
- Muốn đăng nhập tài khoản Google: cài thêm **GmsCore (MicroG)** của ReVanced.
- Không cần root, không giới hạn thiết bị, không hết hạn.

## Đổi icon / tinh chỉnh
Tên app đổi qua `app_name`. Đổi icon và các tùy chọn khác: xem `patches-info.txt` (in trong build) để biết đúng tên option rồi bổ sung cờ `-O "key=value"` trong `.github/workflows/build.yml`.
