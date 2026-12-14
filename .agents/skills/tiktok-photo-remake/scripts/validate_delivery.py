"""Check TikTok carousel export structure without third-party dependencies."""

import argparse
from pathlib import Path
import re
import struct
import sys


SIZE = (1080, 1920)
SUFFIXES = {".jpg": "JPEG", ".jpeg": "JPEG", ".png": "PNG"}
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
JPEG_SIZE_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
PRODUCTS = Path(__file__).resolve().parents[1] / "assets" / "products"


def read_exact(stream, length):
    data = stream.read(length)
    if len(data) != length:
        raise ValueError("图像文件头不完整")
    return data


def jpeg_size(stream):
    while read_exact(stream, 1) == b"\xff":
        marker = read_exact(stream, 1)[0]
        while marker == 0xFF:
            marker = read_exact(stream, 1)[0]
        if marker in {0xDA, 0xD9}:
            break
        length = struct.unpack(">H", read_exact(stream, 2))[0]
        if length < 2:
            raise ValueError("JPEG 段长度无效")
        if marker in JPEG_SIZE_MARKERS:
            if length < 8:
                raise ValueError("JPEG 尺寸段不完整")
            _, height, width = struct.unpack(">BHH", read_exact(stream, 5))
            return width, height
        stream.seek(length - 2, 1)
    raise ValueError("未找到 JPEG 尺寸")


def image_header(path):
    with path.open("rb") as stream:
        signature = stream.read(8)
        if signature == PNG_SIGNATURE:
            if read_exact(stream, 8) != b"\x00\x00\x00\x0dIHDR":
                raise ValueError("未找到 PNG 尺寸")
            return "PNG", struct.unpack(">II", read_exact(stream, 8))
        if signature.startswith(b"\xff\xd8"):
            stream.seek(2)
            return "JPEG", jpeg_size(stream)
    raise ValueError("图片须为 JPEG 或 PNG")


def check_folder(folder, page_count):
    if not folder.is_dir():
        return [f"缺少套图目录 {folder.name}"]
    errors = []
    expected = {f"{number:02d}" for number in range(1, page_count + 1)}
    images = sorted(p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in SUFFIXES)
    for image in images:
        try:
            file_format, size = image_header(image)
            if file_format != SUFFIXES[image.suffix.lower()]:
                errors.append(f"{folder.name}/{image.name} 扩展名与实际格式不匹配")
            if size != SIZE:
                errors.append(f"{folder.name}/{image.name} 实际尺寸为 {size[0]} × {size[1]}")
        except (OSError, ValueError) as error:
            errors.append(f"{folder.name}/{image.name} {error}")
    if len(images) != page_count or {image.stem for image in images} != expected:
        found = ", ".join(image.name for image in images) or "无"
        errors.append(f"{folder.name} 应有 {page_count} 张并按 01 起连续编号，实际为 {found}")
    unsupported = sorted(
        p.name for p in folder.iterdir()
        if p.is_file() and p.suffix.lower() in {".webp", ".gif", ".heic", ".heif", ".avif", ".tif", ".tiff", ".bmp"}
    )
    if unsupported:
        errors.append(f"{folder.name} 有非 JPEG/PNG 图片 " + ", ".join(unsupported))
    return errors


def check_publish_copy(delivery):
    path = delivery / "发布文案.txt"
    try:
        copy = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as error:
        return [f"无法读取发布文案.txt（{error}）"]
    if not copy.strip():
        return ["发布文案.txt 为空"]

    model_names = []
    for p in PRODUCTS.iterdir():
        if p.is_dir() and re.fullmatch(r"[A-Z]+[A-Z0-9]*[0-9][A-Z0-9]*", p.name):
            model_names.append(p.name)
    for model in sorted(model_names):
        spaced = r"[ _\-‐‑–]*".join(map(re.escape, model))
        pattern = r"(?<![A-Z0-9])" + spaced + r"(?![A-Z0-9])"
        if re.search(pattern, copy, flags=re.IGNORECASE | re.ASCII):
            return [f"发布文案中出现平板型号 {model}"]
    return []


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("delivery", type=Path, help="单个交付项目的目录")
    parser.add_argument("--pages", required=True, type=int, help="核对过的参考页数")
    parser.add_argument("--sets", default=4, type=int, help="要求交付的套数，默认 4")
    parser.add_argument("--folder", action="append", help="套图目录名，可重复指定")
    args = parser.parse_args()
    if args.pages < 1 or args.sets < 1:
        parser.error("页数和套数必须大于 0")
    if not args.delivery.is_dir():
        parser.error(f"找不到交付目录 {args.delivery}")
    if args.folder:
        if any(Path(name).name != name or name in {".", ".."} for name in args.folder):
            parser.error("--folder 只接受套图文件夹名称")
        folders = args.folder
    else:
        folders = sorted(
            p.name for p in args.delivery.iterdir()
            if p.is_dir() and re.match(r"^[A-Z]_", p.name)
        )
    errors = []
    if len(folders) != args.sets or len(set(folders)) != args.sets:
        errors.append(f"应有 {args.sets} 个不同的套图目录，实际为 {folders}")
    for name in dict.fromkeys(folders):
        errors.extend(check_folder(args.delivery / name, args.pages))
    errors.extend(check_publish_copy(args.delivery))
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print(f"文件检查通过，{args.sets} 套，每套 {args.pages} 张，1080 × 1920。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
