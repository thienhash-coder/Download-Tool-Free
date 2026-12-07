"""Danh sach tool de tai — CHI SUA FILE NAY khi them tool moi.

Moi tool can:
  id          ma ngan, duy nhat (dung cho nut bam trong bot)
  name        ten hien thi
  tagline     mo ta 1 dong
  description mo ta ngan hien trong the tool
  repo        repo GitHub (owner/repo) de bot lay release moi nhat
  guide_url   link huong dan
  fallback    link cung cua ban dang dung, phong khi GitHub API loi:
              tag, exe_url
"""

FALLBACK_COLAB_060 = {
    "tag": "v0.6.0",
    "exe_url": "https://github.com/thienhash-coder/TMP-Studio-Colab/releases/download/v0.6.0/TMP-Studio-Colab-Setup-0.6.0.exe",
}

TOOLS = [
    {
        "id": "tmp-studio-colab",
        "name": "TMP Studio Colab",
        "tagline": "Thuyết minh tiếng Việt cho video",
        "description": (
            "Tải video nền tảng Trung Quốc, tự làm phụ đề, dịch, "
            "thuyết minh tiếng Việt theo timeline và dựng lại video."
        ),
        "repo": "thienhash-coder/TMP-Studio-Colab",
        "guide_url": "https://github.com/thienhash-coder/TMP-Studio-Colab/blob/main/HUONG%20DAN.txt",
        "fallback": FALLBACK_COLAB_060,
    },
{
    "id": "ten-viet-tat-cua-tool",
    "name": "Tên Tool",
    "tagline": "Mô tả một dòng",
    "description": "Mô tả ngắn hiện trong thẻ tool.",
    "repo": "thienhash-coder/Ten-Repo",
    "guide_url": "https://github.com/thienhash-coder/Ten-Repo/blob/main/HUONG%20DAN.txt",
    "fallback": {
        "tag": "v1.0.0",
        "exe_url": "https://github.com/thienhash-coder/Ten-Repo/releases/download/v1.0.0/Ten-Tool-Setup-1.0.0.exe",
    },
},
]
