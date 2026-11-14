import sys
import argparse
from pathlib import Path
from clipforge.learning.analyzer import LearningAnalyzer

def main():
    parser = argparse.ArgumentParser(description="ClipForge CLI")
    subparsers = parser.add_subparsers(dest="command")

    # 新增 learn-analyze 子命令
    learn_parser = subparsers.add_parser("learn-analyze")
    learn_parser.add_argument("--raw", type=Path, required=True)
    learn_parser.add_argument("--shorts-dir", type=Path, required=True)
    learn_parser.add_argument("--output-dir", type=Path, default=Path("/mnt/hgfs/VideoWorkspace/output/style_learning/"))

    args = parser.parse_args()

    if args.command == "learn-analyze":
        analyzer = LearningAnalyzer()
        profile, report = analyzer.analyze(args.raw, args.shorts_dir, args.output_dir)
        print(f"分析完成！")
        print(f"報告位置: {report}")
        print(f"基準資料檔: {profile}")

if __name__ == "__main__":
    main()
