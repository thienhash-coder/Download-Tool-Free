"""Danh sach tool de tai — CHI SUA FILE NAY khi them tool moi.

Moi tool can:
  id          ma ngan, duy nhat (dung cho nut bam trong bot)
  name        ten hien thi
  tagline     mo ta 1 dong
  description mo ta ngan hien trong the tool
  repo        repo GitHub (owner/repo) de bot lay release moi nhat
  guide_url   link huong dan
  fallback    link cung cua ban dang dung, phong khi GitHub API loi:
              tag, exe_url, zip_url
"""

FALLBACK_COLAB_060 = {
    "tag": "v0.6.0",
    "exe_url": "https://github.com/thienhash-coder/TMP-Studio-Colab/releases/download/v0.6.0/TMP-Studio-Colab-Setup-0.6.0.exe",
    "zip_url": "https://github.com/thienhash-coder/TMP-Studio-Colab/releases/download/v0.6.0/TMP-Studio-Colab-0.6.0.zip",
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
]
