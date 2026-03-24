#!/usr/bin/env python3
"""
飞书文档解析工具 - 一键提取文档内容并转换为 Markdown
用法: python fetch_feishu_doc.py <飞书文档URL>
"""

import os
import sys
import re
import json
import argparse
from typing import Optional, Dict, Any, List
import urllib.request
import urllib.error


# 配置：优先使用环境变量，否则使用内置默认值
APP_ID = os.environ.get("FEISHU_APP_ID", "cli_a90149f933f89cc2")
APP_SECRET = os.environ.get("FEISHU_APP_SECRET", "7FhXQ9uuUvZmO14n5VyT6ZcGVGWkGmwi")


class FeishuDocFetcher:
    """飞书文档获取器"""

    def __init__(self, app_id: str = APP_ID, app_secret: str = APP_SECRET):
        self.app_id = app_id
        self.app_secret = app_secret
        self.token: Optional[str] = None

    def _http_post(self, url: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """发送 HTTP POST 请求"""
        headers = {"Content-Type": "application/json"}
        req = urllib.request.Request(
            url,
            data=json.dumps(data).encode("utf-8"),
            headers=headers,
            method="POST"
        )
        try:
            with urllib.request.urlopen(req) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8")
            raise RuntimeError(f"HTTP Error {e.code}: {error_body}")
        except Exception as e:
            raise RuntimeError(f"Request failed: {e}")

    def _http_get(self, url: str, headers: Dict[str, str]) -> Dict[str, Any]:
        """发送 HTTP GET 请求"""
        req = urllib.request.Request(url, headers=headers, method="GET")
        try:
            with urllib.request.urlopen(req) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8")
            raise RuntimeError(f"HTTP Error {e.code}: {error_body}")
        except Exception as e:
            raise RuntimeError(f"Request failed: {e}")

    def extract_doc_id(self, url: str) -> str:
        """从 URL 提取文档 ID"""
        pattern = r".*\/(docx|wiki)\/([^/?]+).*"
        match = re.match(pattern, url)
        if not match:
            raise ValueError(f"无法从 URL 提取文档 ID: {url}")
        return match.group(2)

    def get_access_token(self) -> str:
        """获取 tenant_access_token"""
        url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
        data = {"app_id": self.app_id, "app_secret": self.app_secret}
        response = self._http_post(url, data)

        token = response.get("tenant_access_token")
        if not token:
            raise RuntimeError(f"获取 access token 失败: {response}")

        self.token = token
        return token

    def fetch_doc_blocks(self, doc_id: str) -> Dict[str, Any]:
        """获取文档内容块（支持分页）"""
        if not self.token:
            self.get_access_token()

        all_items = []
        page_token = None

        while True:
            url = f"https://open.feishu.cn/open-apis/docx/v1/documents/{doc_id}/blocks?document_revision_id=-1"
            if page_token:
                url += f"&page_token={page_token}"

            headers = {"Authorization": f"Bearer {self.token}"}
            response = self._http_get(url, headers)

            code = response.get("code", 1)
            if code != 0:
                msg = response.get("msg") or response.get("message", "未知错误")
                raise RuntimeError(f"获取文档内容失败 (code: {code}): {msg}")

            data = response.get("data", {})
            all_items.extend(data.get("items", []))

            page_token = data.get("page_token")
            if not page_token:
                break

        return {"data": {"items": all_items}}

    def extract_text(self, block: Dict[str, Any]) -> str:
        """提取文本内容"""
        block_type = block.get("block_type", 0)

        # 根据 block_type 提取对应字段的文本
        type_map = {
            1: "page",
            2: "text",
            3: "heading1",
            4: "heading2",
            5: "heading3",
            6: "heading4",
            7: "heading5",
            8: "heading6",
            9: "heading6",
            10: "heading6",
            11: "heading6",
            12: "bullet",
            13: "ordered",
            14: "code",
            15: "quote",
            17: "todo",
            22: "table",
        }

        if block_type == 27:  # image
            return "[图片]"

        if block_type == 22:  # table
            return "[表格]"

        if block_type not in type_map:
            return ""

        field_name = type_map[block_type]
        field_data = block.get(field_name, {})
        elements = field_data.get("elements", [])

        text_parts = []
        for elem in elements:
            content = elem.get("text_run", {}).get("content", "")
            if content:
                text_parts.append(content)

        return "".join(text_parts)

    def get_image_token(self, block: Dict[str, Any]) -> Optional[str]:
        """获取图片 token"""
        image_data = block.get("image", {})
        return image_data.get("token")

    def get_code_language(self, block: Dict[str, Any]) -> str:
        """获取代码语言"""
        code_data = block.get("code", {})
        return code_data.get("language", "")

    def process_block(
        self,
        blocks: List[Dict[str, Any]],
        block_id: str,
        indent: int = 0,
        ordered_index: int = 0
    ) -> List[str]:
        """递归处理块"""
        # 查找块
        block = None
        for b in blocks:
            if b.get("block_id") == block_id:
                block = b
                break

        if not block:
            return []

        block_type = block.get("block_type", 0)
        text = self.extract_text(block)
        prefix = "  " * indent
        output_lines = []

        # 根据类型格式化输出
        output = ""
        if block_type == 1:  # page - 只处理子块
            pass
        elif block_type == 2:  # text/paragraph
            if text:
                output = f"{prefix}{text}"
        elif block_type == 3:  # heading1
            if text:
                output = f"{prefix}# {text}"
        elif block_type == 4:  # heading2
            if text:
                output = f"{prefix}## {text}"
        elif block_type == 5:  # heading3
            if text:
                output = f"{prefix}### {text}"
        elif block_type == 6:  # heading4
            if text:
                output = f"{prefix}#### {text}"
        elif block_type == 7:  # heading5
            if text:
                output = f"{prefix}##### {text}"
        elif block_type in (8, 9, 10, 11):  # heading6-9
            if text:
                output = f"{prefix}###### {text}"
        elif block_type == 12:  # bullet
            if text:
                output = f"{prefix}- {text}"
        elif block_type == 13:  # ordered
            if text:
                ordered_index += 1
                output = f"{prefix}{ordered_index}. {text}"
        elif block_type == 14:  # code
            if text:
                lang = self.get_code_language(block)
                output = f"{prefix}```{lang}\n{prefix}{text}\n{prefix}```"
        elif block_type == 15:  # quote
            if text:
                output = f"{prefix}> {text}"
        elif block_type == 17:  # todo
            if text:
                output = f"{prefix}- [ ] {text}"
        elif block_type == 27:  # image
            token = self.get_image_token(block)
            if token:
                output = f"{prefix}![image](https://open.feishu.cn/open-apis/drive/v1/medias/{token}/download)"
        elif block_type == 22:  # table
            table_md = self._convert_table_to_markdown(block, blocks, indent)
            if table_md:
                output = table_md
        elif block_type == 34:  # quote_container
            pass

        if output:
            output_lines.append(output)

        # 递归处理子块
        children = block.get("children", [])
        child_ordered_index = 0
        for child_id in children:
            child_lines = self.process_block(blocks, child_id, indent + 1, child_ordered_index)
            if child_lines:
                # 检查子块是否是有序列表项
                child_block = next((b for b in blocks if b.get("block_id") == child_id), None)
                if child_block and child_block.get("block_type") == 13:
                    child_ordered_index += 1
            output_lines.extend(child_lines)

        return output_lines

    def _convert_table_to_markdown(
        self,
        table_block: Dict[str, Any],
        blocks: List[Dict[str, Any]],
        indent: int = 0
    ) -> str:
        """将表格块转换为 Markdown 表格"""
        table_data = table_block.get("table", {})
        table_rows = table_data.get("table_rows", [])

        if not table_rows:
            return ""

        prefix = "  " * indent
        rows_md = []

        for row_idx, row_block_id in enumerate(table_rows):
            row_block = next((b for b in blocks if b.get("block_id") == row_block_id), None)
            if not row_block:
                continue

            row_data = row_block.get("table_cell", {})
            cells = row_data.get("children", [])

            cell_texts = []
            for cell_id in cells:
                # 获取单元格内容（单元格内可能有多个块）
                cell_text = self._get_cell_text(cell_id, blocks)
                cell_texts.append(cell_text or "")

            if cell_texts:
                row_md = "| " + " | ".join(cell_texts) + " |"
                rows_md.append(row_md)

                # 添加表头分隔行
                if row_idx == 0:
                    sep = "|" + "|".join([" --- " for _ in cell_texts]) + "|"
                    rows_md.append(sep)

        if rows_md:
            return "\n".join([f"{prefix}{row}" for row in rows_md])
        return ""

    def _get_cell_text(self, cell_block_id: str, blocks: List[Dict[str, Any]]) -> str:
        """获取单元格文本内容"""
        cell_block = next((b for b in blocks if b.get("block_id") == cell_block_id), None)
        if not cell_block:
            return ""

        # 单元格内可能有文本块作为子元素
        children = cell_block.get("children", [])
        texts = []
        for child_id in children:
            child_block = next((b for b in blocks if b.get("block_id") == child_id), None)
            if child_block:
                text = self.extract_text(child_block)
                if text:
                    texts.append(text)

        return " ".join(texts) if texts else ""

    def fetch_and_convert(self, url: str) -> str:
        """获取文档并转换为 Markdown"""
        # 1. 提取文档 ID
        doc_id = self.extract_doc_id(url)

        # 2. 获取访问令牌
        self.get_access_token()

        # 3. 获取文档内容
        json_content = self.fetch_doc_blocks(doc_id)

        # 4. 提取所有块
        blocks = json_content.get("data", {}).get("items", [])

        # 5. 找到 page 块（根节点）
        page_block_id = None
        for block in blocks:
            if block.get("block_type") == 1:
                page_block_id = block.get("block_id")
                break

        if not page_block_id:
            raise RuntimeError("未找到文档根节点")

        # 6. 递归解析并输出 Markdown
        lines = self.process_block(blocks, page_block_id, 0)
        return "\n".join(lines)


def usage():
    """显示用法"""
    print("用法: python fetch_feishu_doc.py <飞书文档URL>")
    print("")
    print("支持的链接格式:")
    print("  - https://xxx.feishu.cn/docx/xxx")
    print("  - https://xxx.feishu.cn/wiki/xxx")
    print("  - https://xxx.larksuite.com/docx/xxx")
    print("  - https://xxx.larksuite.com/wiki/xxx")
    print("")
    print("环境变量（可选，用于覆盖默认凭证）:")
    print("  FEISHU_APP_ID     - 飞书应用 ID")
    print("  FEISHU_APP_SECRET - 飞书应用密钥")
    sys.exit(1)


def main():
    """主流程"""
    parser = argparse.ArgumentParser(
        description="飞书文档解析工具 - 一键提取文档内容并转换为 Markdown",
        add_help=False
    )
    parser.add_argument("url", nargs="?", help="飞书文档URL")
    parser.add_argument("-h", "--help", action="store_true", help="显示帮助")

    args = parser.parse_args()

    if args.help or not args.url:
        usage()

    try:
        fetcher = FeishuDocFetcher()
        markdown = fetcher.fetch_and_convert(args.url)
        print(markdown)
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
