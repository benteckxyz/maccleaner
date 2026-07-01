#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import shutil
import math
import subprocess
from pathlib import Path

# ANSI colors for premium terminal design
BLUE = "\033[94m"
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
BOLD = "\033[1m"
RESET = "\033[0m"

HOME = Path.home()
DEFAULT_WORKSPACE = Path("/Volumes/MP Network/Vibecodes")

def format_size(size_bytes):
    if size_bytes == 0:
        return "0 B"
    size_name = ("B", "KB", "MB", "GB", "TB")
    i = int(math.log(size_bytes) / math.log(1024))
    p = pow(1024, i)
    s = round(size_bytes / p, 2)
    return f"{s} {size_name[i]}"

def parse_size_to_bytes(size_str):
    size_str = size_str.upper().strip()
    if not size_str or size_str == "0B" or size_str == "0":
        return 0
    units = {"B": 1, "KB": 1024, "MB": 1024**2, "GB": 1024**3, "TB": 1024**4}
    for unit, multiplier in units.items():
        if size_str.endswith(unit):
            try:
                num = float(size_str.replace(unit, "").strip())
                return int(num * multiplier)
            except ValueError:
                pass
    single_units = {"K": 1024, "M": 1024**2, "G": 1024**3, "T": 1024**4}
    for unit, multiplier in single_units.items():
        if size_str.endswith(unit):
            try:
                num = float(size_str.replace(unit, "").strip())
                return int(num * multiplier)
            except ValueError:
                pass
    return 0

def get_dir_size_and_count(path, max_depth=None, current_depth=0):
    total_size = 0
    file_count = 0
    if max_depth is not None and current_depth > max_depth:
        return 0, 0
    try:
        for entry in os.scandir(path):
            if entry.is_file(follow_symlinks=False):
                total_size += entry.stat().st_size
                file_count += 1
            elif entry.is_dir(follow_symlinks=False):
                s, c = get_dir_size_and_count(entry.path, max_depth, current_depth + 1)
                total_size += s
                file_count += c
    except OSError:
        pass
    return total_size, file_count

def get_docker_reclaimable_size():
    try:
        res = subprocess.run(["docker", "system", "df"], capture_output=True, text=True, timeout=3)
        if res.returncode != 0:
            return 0
        
        reclaimable_bytes = 0
        for line in res.stdout.splitlines():
            if any(k in line for k in ["Images", "Containers", "Local Volumes", "Build Cache"]):
                parts = line.split()
                if len(parts) >= 5:
                    reclaim_str = parts[4]
                    if '(' in reclaim_str:
                        reclaim_str = reclaim_str.split('(')[0]
                    reclaimable_bytes += parse_size_to_bytes(reclaim_str)
        return reclaimable_bytes
    except Exception:
        return 0

def resolve_junk_paths():
    resolved = {}
    
    paths = {
        # System & Browsers Caches
        "Chrome Cache (Trình duyệt Chrome)": HOME / "Library/Caches/Google/Chrome",
        "Firefox Cache (Trình duyệt Firefox)": HOME / "Library/Caches/Firefox",
        "Safari Cache (Trình duyệt Safari)": HOME / "Library/Caches/com.apple.Safari",
        "QuickLook Cache (Xem nhanh macOS)": HOME / "Library/Caches/com.apple.QuickLookDaemon",
        "iCloud Sync Cache (Bộ đệm iCloud)": HOME / "Library/Caches/com.apple.bird",
        "Thư mục Cache Người Dùng (Library/Caches)": HOME / "Library/Caches",
        "Thư mục Cache Chung (~/.cache)": HOME / ".cache",
        "Logs Báo Cáo Lỗi Ứng Dụng (DiagnosticReports)": HOME / "Library/Logs/DiagnosticReports",
        "Logs Người Dùng (Library/Logs)": HOME / "Library/Logs",
        "Trash (Thùng rác hệ thống)": HOME / ".Trash",
        
        # Communication Apps
        "Slack Application Cache": HOME / "Library/Application Support/Slack/Cache",
        "Slack Web Cache": HOME / "Library/Application Support/Slack/Service Worker/CacheStorage",
        "Discord Cache": HOME / "Library/Application Support/discord/Cache",
        "Discord Code Cache": HOME / "Library/Application Support/discord/Code Cache",
        
        # Media & Entertainment
        "CapCut App Cache (Tệp cache tạm thời CapCut)": HOME / "Library/Containers/com.lemon.lvonmac/Data/Library/Caches",
        "CapCut Media Cache (Hiệu ứng, hiệu cảnh, font đã tải)": HOME / "Library/Containers/com.lemon.lvonmac/Data/Library/Application Support/com.lemon.lvonmac/Cache",
        "Spotify Cache (Nhạc trực tuyến)": HOME / "Library/Caches/com.spotify.client",
        "Spotify Persistent Cache": HOME / "Library/Application Support/Spotify/PersistentCache",
        "Adobe Media Cache (Tệp cache Premiere/After Effects)": HOME / "Library/Application Support/Adobe/Common/Media Cache Files",
        
        # Package Managers Caches
        "npm Cache (Thư viện Node.js)": HOME / ".npm/_cacache",
        "Yarn Cache (Thư viện Node.js)": HOME / "Library/Caches/Yarn",
        "pip Cache (Thư viện Python)": HOME / "Library/Caches/pip",
        "Homebrew Cache (Phần mềm macOS)": HOME / "Library/Caches/Homebrew",
        "CocoaPods Cache (Thư viện Swift/iOS)": HOME / "Library/Caches/CocoaPods",
        "Gradle Cache (Bộ cài Java/Android)": HOME / ".gradle/caches",
        "Ruby Gem Cache": HOME / ".gem",
        "PHP Composer Cache": HOME / ".composer/cache",
        
        # IDEs & Text Editors
        "VS Code Workspace Cache": HOME / "Library/Application Support/Code/Cache",
        "VS Code CachedData (Dữ liệu cache mở rộng)": HOME / "Library/Application Support/Code/CachedData",
        
        # Xcode Caches
        "Xcode DerivedData (Dữ liệu biên dịch iOS/macOS)": HOME / "Library/Developer/Xcode/DerivedData",
        "Xcode Archives (Bản build đóng gói cũ)": HOME / "Library/Developer/Xcode/Archives",
        "Xcode iOS DeviceSupport (Tệp thiết bị iOS cũ)": HOME / "Library/Developer/Xcode/iOS DeviceSupport",
        
        # Backups & Other Large Junk
        "Tệp đính kèm Mail đã tải về (Mail Downloads)": HOME / "Library/Containers/com.apple.mail/Data/Library/Mail Downloads",
        "iOS Backups (Sao lưu thiết bị iPhone/iPad cũ)": HOME / "Library/Application Support/MobileSync/Backup",
    }
    
    group_containers = HOME / "Library/Group Containers"
    if group_containers.exists():
        for item in group_containers.glob("*.ru.telegram"):
            tg_cache = item / "Library/Caches"
            if tg_cache.exists():
                paths["Telegram Media Cache"] = tg_cache
                
    jb_cache = HOME / "Library/Caches/JetBrains"
    if jb_cache.exists():
        paths["JetBrains IDE Caches (WebStorm/PyCharm/IntelliJ)"] = jb_cache
        
    google_cache = HOME / "Library/Caches/Google"
    if google_cache.exists():
        for item in google_cache.glob("AndroidStudio*"):
            paths[f"Android Studio Cache ({item.name})"] = item
            
    for name, path in paths.items():
        if path.exists():
            resolved[name] = path
            
    return resolved

def scan_project_dir(base_path):
    project_caches = []
    targets = {"node_modules", ".next", "dist", "build", ".turbo", "out", "target"}
    
    def recursive_scan(current_path, depth):
        if depth > 4:
            return
        try:
            for entry in os.scandir(current_path):
                if entry.is_dir(follow_symlinks=False):
                    if entry.name in targets:
                        size, count = get_dir_size_and_count(entry.path)
                        if size > 0:
                            project_caches.append({
                                "name": f"Dự án {Path(entry.path).parent.name} ({entry.name})",
                                "path": entry.path,
                                "size": size,
                                "files": count,
                                "type": "project"
                            })
                    else:
                        recursive_scan(entry.path, depth + 1)
        except OSError:
            pass

    recursive_scan(base_path, 1)
    return project_caches

def scan_large_files(base_path, size_threshold_bytes=150 * 1024 * 1024):
    large_files = []
    skip_dirs = {
        "Library", "Applications", "System", "Volumes", "cores", "private", "usr", "bin", "sbin", "dev", "opt",
        ".gemini", ".npm", ".nvm", ".rustup", ".cargo", "node_modules", ".git"
    }

    def walk_and_find(current_path):
        try:
            for entry in os.scandir(current_path):
                if entry.is_file(follow_symlinks=False):
                    try:
                        stat = entry.stat()
                        if stat.st_size >= size_threshold_bytes:
                            large_files.append({
                                "name": entry.name,
                                "path": entry.path,
                                "size": stat.st_size,
                                "type": "large_file"
                            })
                    except OSError:
                        pass
                elif entry.is_dir(follow_symlinks=False):
                    if entry.name not in skip_dirs and not entry.name.startswith("."):
                        walk_and_find(entry.path)
        except OSError:
            pass

    walk_and_find(base_path)
    return large_files

def clean_directory_contents(path):
    deleted_size = 0
    deleted_files = 0
    failed_files = 0

    if not os.path.exists(path):
        return 0, 0, 0

    for entry in os.scandir(path):
        try:
            if entry.is_file(follow_symlinks=False) or entry.is_symlink():
                size = entry.stat().st_size
                os.unlink(entry.path)
                deleted_size += size
                deleted_files += 1
            elif entry.is_dir(follow_symlinks=False):
                dir_size = 0
                for root, dirs, files in os.walk(entry.path):
                    for f in files:
                        fp = os.path.join(root, f)
                        try:
                            dir_size += os.path.getsize(fp)
                        except OSError:
                            pass
                shutil.rmtree(entry.path)
                deleted_size += dir_size
                deleted_files += 1
        except Exception:
            failed_files += 1
            
    return deleted_size, deleted_files, failed_files

def clean_item(item):
    if item["type"] == "docker":
        try:
            subprocess.run(["docker", "system", "prune", "-a", "-f", "--volumes"], capture_output=True, text=True)
            subprocess.run(["docker", "builder", "prune", "-a", "-f"], capture_output=True, text=True)
            return item["size"], 1, 0
        except Exception:
            return 0, 0, 1

    path = Path(item["path"])
    if not path.exists():
        return 0, 0, 0

    if item["type"] == "large_file":
        try:
            size = path.stat().st_size
            if path.suffix == ".log":
                open(path, "w").close()
                return size, 1, 0
            else:
                os.unlink(path)
                return size, 1, 0
        except Exception:
            return 0, 0, 1
    elif item["type"] == "system":
        return clean_directory_contents(path)
    else:
        try:
            dir_size = 0
            for root, dirs, files in os.walk(path):
                for f in files:
                    try:
                        dir_size += os.path.getsize(os.path.join(root, f))
                    except OSError:
                        pass
            shutil.rmtree(path)
            return dir_size, 1, 0
        except Exception:
            return 0, 0, 1

def main():
    print(f"\n{BOLD}{CYAN}===================================================={RESET}")
    print(f"{BOLD}{GREEN}      TRÌNH DỌN DẸP HỆ THỐNG & CACHE SIÊU TOÀN DIỆN     {RESET}")
    print(f"{BOLD}{CYAN}===================================================={RESET}\n")

    workspace_input = input(f"Nhập đường dẫn Workspace cần quét thêm (Nhấn Enter để dùng mặc định: {DEFAULT_WORKSPACE}): ").strip()
    workspace_path = Path(workspace_input) if workspace_input else DEFAULT_WORKSPACE

    print(f"\n{BLUE}[*] Đang quét toàn bộ cache hệ thống, ứng dụng, logs và file lớn...{RESET}")
    
    scanned_items = []
    
    # 1. Scan System, Application & Dev Caches
    system_paths = resolve_junk_paths()
    for name, path in system_paths.items():
        size, count = get_dir_size_and_count(path)
        if size > 0:
            scanned_items.append({
                "name": name,
                "path": str(path),
                "size": size,
                "files": count,
                "type": "system"
            })
            
    # 2. Scan Docker unused sizes
    docker_reclaimable = get_docker_reclaimable_size()
    if docker_reclaimable > 0:
        scanned_items.append({
            "name": "Docker Unused Images & Containers (Docker Prune)",
            "path": "DOCKER_PRUNE_CMD",
            "size": docker_reclaimable,
            "files": 1,
            "type": "docker"
        })

    # 3. Scan Workspace Caches
    if workspace_path.exists():
        proj_results = scan_project_dir(workspace_path)
        scanned_items.extend(proj_results)
        
    # 4. Scan Large Files in HOME (>150MB)
    large_files = scan_large_files(HOME)
    scanned_items.extend(large_files)
    
    # Sort items by size descending
    scanned_items.sort(key=lambda x: x["size"], reverse=True)
    
    if not scanned_items:
        print(f"\n{GREEN}[✓] Tuyệt vời! Không phát hiện tệp rác hoặc cache nào cần dọn dẹp.{RESET}")
        return

    # Print results
    print(f"\n{BOLD}{CYAN}--- DANH SÁCH DỮ LIỆU CÓ THỂ GIẢI PHÓNG ---{RESET}\n")
    print(f"{BOLD}{'STT':<4} | {'Danh Mục / Đường Dẫn':<65} | {'Dung Lượng':<12} | {'Số Tệp':<10}{RESET}")
    print("-" * 100)
    
    for idx, item in enumerate(scanned_items, 1):
        size_str = format_size(item["size"])
        files_str = str(item.get("files", 1))
        
        if item["type"] == "docker":
            path_display = "Thực thi lệnh dọn dẹp Docker Daemon"
            name_with_desc = f"{item['name']} ({path_display})"
        elif item["type"] == "large_file":
            path_display = item["path"]
            if len(path_display) > 62:
                path_display = "..." + path_display[-59:]
            name_with_desc = f"Tệp Lớn: {item['name']} ({path_display})"
        else:
            path_display = item["path"]
            if len(path_display) > 62:
                path_display = "..." + path_display[-59:]
            name_with_desc = f"{item['name']} ({path_display})"
        
        # Colorize based on type
        if item["type"] == "system":
            color = GREEN
        elif item["type"] == "project":
            color = YELLOW
        elif item["type"] == "docker":
            color = CYAN
        else:
            color = RED
            
        print(f"{idx:<4} | {color}{name_with_desc:<65}{RESET} | {BOLD}{size_str:<12}{RESET} | {files_str:<10}")

    total_scanned = sum(item["size"] for item in scanned_items)
    print("-" * 100)
    print(f"{BOLD}TỔNG DUNG LƯỢNG PHÁT HIỆN: {GREEN}{format_size(total_scanned)}{RESET}\n")
    
    # Selection menu
    print(f"{BOLD}Hướng dẫn lựa chọn:{RESET}")
    print(f"  - Nhập số thứ tự riêng lẻ (Ví dụ: {CYAN}1,3,5{RESET})")
    print(f"  - Nhập khoảng số thứ tự (Ví dụ: {CYAN}1-5{RESET})")
    print(f"  - Nhập {CYAN}all{RESET} để chọn tất cả")
    print(f"  - Nhập {CYAN}q{RESET} để thoát chương trình")
    
    selection = input(f"\n{BOLD}Lựa chọn của bạn là gì? {RESET}").strip().lower()
    if not selection or selection == 'q':
        print(f"\n{BLUE}[*] Đã hủy thao tác. Hẹn gặp lại bạn lần sau!{RESET}\n")
        return
        
    selected_indices = set()
    if selection == 'all':
        selected_indices = set(range(len(scanned_items)))
    else:
        parts = selection.split(',')
        for part in parts:
            part = part.strip()
            if '-' in part:
                try:
                    start, end = map(int, part.split('-'))
                    selected_indices.update(range(start - 1, end))
                except ValueError:
                    pass
            else:
                try:
                    selected_indices.add(int(part) - 1)
                except ValueError:
                    pass
                    
    selected_indices = {i for i in selected_indices if 0 <= i < len(scanned_items)}
    
    if not selected_indices:
        print(f"\n{RED}[!] Lựa chọn không hợp lệ!{RESET}\n")
        return
        
    # Confirm deletion
    print(f"\n{BOLD}{YELLOW}[!] Bạn đã chọn xóa các mục sau:{RESET}")
    total_to_delete = 0
    for idx in sorted(selected_indices):
        item = scanned_items[idx]
        total_to_delete += item["size"]
        print(f"  - {item['name']} ({format_size(item['size'])})")
        
    print(f"\nTổng dung lượng sẽ giải phóng: {BOLD}{GREEN}{format_size(total_to_delete)}{RESET}")
    confirm = input(f"{BOLD}{RED}Bạn có chắc chắn muốn XÓA VĨNH VIỄN các mục này không? (y/N): {RESET}").strip().lower()
    
    if confirm != 'y':
        print(f"\n{BLUE}[*] Đã hủy thao tác dọn dẹp. Chưa có tệp tin nào bị xóa.{RESET}\n")
        return
        
    print(f"\n{BLUE}[*] Đang tiến hành dọn dẹp...{RESET}")
    total_freed = 0
    success_count = 0
    fail_count = 0
    
    for idx in sorted(selected_indices):
        item = scanned_items[idx]
        freed, success, failed = clean_item(item)
        total_freed += freed
        if success > 0:
            success_count += success
        if failed > 0:
            fail_count += failed
            
    print(f"\n{BOLD}{GREEN}[✓] HOÀN TẤT DỌN DẸP!{RESET}")
    print(f"  - Tổng dung lượng đã giải phóng thực tế: {BOLD}{GREEN}{format_size(total_freed)}{RESET}")
    print(f"  - Số mục đã dọn dẹp thành công: {success_count}")
    if fail_count > 0:
        print(f"  - Số mục bị lỗi hoặc đang bị khóa: {RED}{fail_count}{RESET} (Có thể do ứng dụng chứa cache đó đang chạy)")
    print()

if __name__ == "__main__":
    main()
