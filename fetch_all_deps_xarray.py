import json
import subprocess
import sys
from pathlib import Path

# ===================== 配置 =====================
CHANNEL = "https://mirrors.tuna.tsinghua.edu.cn/anaconda/cloud/conda-forge"
PLATFORM = "linux-64"
OUTPUT_FILE = "url_xarray.txt"

visited_packages = set()  # 已经处理过的包名
all_urls = set()

def conda_search(package_name):
    """查询包的所有版本（修复版）"""
    cmd = [
        "conda", "search",
        "--json",
        "--override-channels",
        "-c", CHANNEL,
        "--platform", PLATFORM,
        package_name
    ]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30
        )
        if result.returncode != 0:
            return {}
        return json.loads(result.stdout)
    except Exception as e:
        return {}

def process_package(pkg_name):
    if pkg_name in visited_packages:
        return
    visited_packages.add(pkg_name)

    print(f"🔍 处理包：{pkg_name}")
    data = conda_search(pkg_name)

    if not isinstance(data, dict) or pkg_name not in data:
        return

    # 遍历这个包的 **所有版本**
    for version_info in data[pkg_name]:
        url = version_info.get("url")
        if url:
            all_urls.add(url)

        # 处理这个版本的 **所有依赖**
        depends = version_info.get("depends", [])
        for dep_str in depends:
            if not dep_str:
                continue
            # 提取纯净包名（去掉版本约束）
            dep_name = dep_str.split()[0]
            for c in "=<>":
                dep_name = dep_name.split(c)[0]
            process_package(dep_name.strip())

def main():
    print("🚀 开始递归搜索 xarray 所有依赖（全版本）...\n")
    process_package("xarray")

    # 写入结果
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        for u in sorted(all_urls):
            f.write(u + "\n")

    print(f"\n✅ 完成！共收集 {len(all_urls)} 个全版本URL → url.txt")

if __name__ == "__main__":
    main()