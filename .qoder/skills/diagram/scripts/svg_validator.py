#!/usr/bin/env python3
"""
SVG 架构图验证脚本
检查生成的 SVG 是否符合 diagram 技能规范
"""

import sys
import re
from pathlib import Path
from xml.etree import ElementTree as ET


class SVGValidator:
    """SVG 规范验证器"""

    # 预设配色方案
    VALID_COLORS = {
        '#F1EFE8', '#5F5E5A', '#444441',  # c-gray
        '#E6F1FB', '#185FA5', '#0C447C',  # c-blue
        '#E1F5EE', '#0F6E56', '#085041',  # c-teal
        '#EEEDFE', '#534AB7', '#3C3489',  # c-purple
        '#FAEEDA', '#854F0B', '#633806',  # c-amber
        '#FAECE7', '#993C1D', '#712B13',  # c-coral
        '#FCEBEB', '#A32D2D', '#791F1F',  # c-red
        '#888780',  # 连接线颜色
    }

    # 推荐 viewBox 尺寸
    VALID_VIEWBOX_PATTERNS = [
        r'0 0 680 790',   # 标准型
        r'0 0 960 540',   # 宽型
        r'0 0 680 960',   # 高型
        r'0 0 800 800',   # 方型
    ]

    def __init__(self, svg_path: str):
        self.svg_path = Path(svg_path)
        self.errors = []
        self.warnings = []

    def validate(self) -> bool:
        """执行完整验证"""
        if not self.svg_path.exists():
            self.errors.append(f"文件不存在: {self.svg_path}")
            return False

        try:
            content = self.svg_path.read_text(encoding='utf-8')
            root = ET.fromstring(content)
        except ET.ParseError as e:
            self.errors.append(f"XML 解析错误: {e}")
            return False
        except Exception as e:
            self.errors.append(f"读取文件错误: {e}")
            return False

        # 执行各项验证
        self._validate_namespace(root)
        self._validate_viewbox(root)
        self._validate_defs(root)
        self._validate_animation(content)
        self._validate_colors(content)

        return len(self.errors) == 0

    def _validate_namespace(self, root: ET.Element):
        """验证 SVG 命名空间"""
        if 'svg' not in root.tag:
            self.errors.append("根元素必须是 <svg>")

    def _validate_viewbox(self, root: ET.Element):
        """验证 viewBox 属性"""
        viewbox = root.get('viewBox', '')
        if not viewbox:
            self.errors.append("缺少 viewBox 属性")
            return

        matched = any(re.match(pattern, viewbox) for pattern in self.VALID_VIEWBOX_PATTERNS)
        if not matched:
            self.warnings.append(f"viewBox '{viewbox}' 不在推荐列表中")

    def _validate_defs(self, root: ET.Element):
        """验证 defs 定义"""
        defs = root.find('.//{http://www.w3.org/2000/svg}defs')
        if defs is None:
            defs = root.find('.//defs')

        if defs is None:
            self.warnings.append("缺少 <defs> 定义（建议包含 arrow marker 和 style）")
            return

        # 检查 arrow marker
        content = ET.tostring(root, encoding='unicode')
        if 'id="arrow"' not in content and "id='arrow'" not in content:
            self.warnings.append("缺少 arrow marker 定义")

    def _validate_animation(self, content: str):
        """验证动画相关"""
        has_animation = 'animation' in content or '@keyframes' in content
        if not has_animation:
            self.warnings.append("未检测到动画效果（建议添加入场动画）")

    def _validate_colors(self, content: str):
        """验证颜色使用"""
        # 提取所有颜色值
        color_pattern = r'#[0-9A-Fa-f]{6}'
        found_colors = set(re.findall(color_pattern, content))

        invalid_colors = found_colors - self.VALID_COLORS
        if invalid_colors:
            self.warnings.append(f"使用了非预设配色: {invalid_colors}")

    def report(self):
        """输出验证报告"""
        print(f"\n验证文件: {self.svg_path}")
        print("=" * 50)

        if self.errors:
            print(f"\n❌ 错误 ({len(self.errors)}):")
            for err in self.errors:
                print(f"  - {err}")

        if self.warnings:
            print(f"\n⚠️ 警告 ({len(self.warnings)}):")
            for warn in self.warnings:
                print(f"  - {warn}")

        if not self.errors and not self.warnings:
            print("\n✅ 验证通过！")

        print("=" * 50)


def main():
    if len(sys.argv) < 2:
        print("用法: python3 svg_validator.py <svg文件路径>")
        sys.exit(1)

    svg_path = sys.argv[1]
    validator = SVGValidator(svg_path)
    is_valid = validator.validate()
    validator.report()

    sys.exit(0 if is_valid else 1)


if __name__ == '__main__':
    main()
