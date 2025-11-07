# -*- coding: utf-8 -*-
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import black
import os

# 사용 가능한 폰트 옵션
AVAILABLE_FONTS = {
    'myeongjo': 'HYSMyeongJo-Medium',
    'heiseiKaku': 'HeiseiKakuGo-W5',
    'heiseiMin': 'HeiseiMin-W3'
}

def register_font(font_name='myeongjo'):
    """폰트를 등록합니다."""
    if font_name in AVAILABLE_FONTS:
        pdfmetrics.registerFont(UnicodeCIDFont(AVAILABLE_FONTS[font_name]))
        return AVAILABLE_FONTS[font_name]
    else:
        # 기본 폰트
        pdfmetrics.registerFont(UnicodeCIDFont('HYSMyeongJo-Medium'))
        return 'HYSMyeongJo-Medium'

def register_system_font(font_path, font_name):
    """시스템 폰트를 등록합니다 (TTF 파일)."""
    if os.path.exists(font_path):
        pdfmetrics.registerFont(TTFont(font_name, font_path))
        return font_name
    return None

def draw_grid(c, origin_x, origin_y, cols, rows, cell, cross=True):
    """격자와 점선 십자가를 그립니다."""
    for i in range(rows + 1):
        c.line(origin_x, origin_y - i * cell, origin_x + cols * cell, origin_y - i * cell)
    for j in range(cols + 1):
        c.line(origin_x + j * cell, origin_y, origin_x + j * cell, origin_y - rows * cell)
    if cross:
        for r in range(rows):
            for col in range(cols):
                cx = origin_x + col * cell + cell / 2.0
                cy = origin_y - r * cell - cell / 2.0
                c.setDash(1, 2)
                c.line(cx, cy - cell / 3.0, cx, cy + cell / 3.0)
                c.line(cx - cell / 3.0, cy, cx + cell / 3.0, cy)
                c.setDash()

def make_filled_pdf(path, text, cols=10, rows=15, cell=48, font_size=28, title="", font_name='myeongjo'):
    """입력한 한글을 칸에 자동 줄바꿈하며 출력하는 PDF."""
    # 폰트 등록
    selected_font = register_font(font_name)
    
    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4
    margin_left = 40
    margin_top = height - 60
    c.setFont(selected_font, 12)
    c.drawString(margin_left, margin_top + 20, "(  " + title + "  )")
    draw_grid(c, margin_left, margin_top, cols, rows, cell, cross=True)
    c.setFont(selected_font, font_size)
    idx = 0
    for r in range(rows):
        for col in range(cols):
            if idx >= len(text):
                break
            x = margin_left + col * cell + cell * 0.28
            y = margin_top - r * cell - cell * 0.72
            c.drawString(x, y, text[idx])
            idx += 1
        if idx >= len(text):
            break
    c.showPage()
    c.save()

def make_fillable_pdf(path, preset_text="", cols=10, rows=15, cell=48, font_size=20, title="", font_name='myeongjo'):
    """각 칸을 입력 가능한 1자짜리 폼 필드로 만드는 PDF."""
    # 폰트 등록
    selected_font = register_font(font_name)
    
    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4
    margin_left = 40
    margin_top = height - 60
    c.setFont(selected_font, 12)
    c.drawString(margin_left, margin_top + 20, "(  " + title + "  )")
    draw_grid(c, margin_left, margin_top, cols, rows, cell, cross=True)

    idx = 0
    for r in range(rows):
        for col in range(cols):
            value = ""
            if idx < len(preset_text):
                value = preset_text[idx]
                idx += 1
            x = margin_left + col * cell + 1
            y = margin_top - (r + 1) * cell + 1
            c.acroForm.textfield(
                name=f"c_{r}_{col}",
                value=value,
                x=x, y=y,
                width=cell - 2, height=cell - 2,
                maxlen=1,
                fontName="Helvetica",  # 표준 폰트 (AcroForm 호환)
                fontSize=font_size,
                borderWidth=0,
                textColor=black,
                fillColor=None,
                forceBorder=False
            )
    c.showPage()
    c.save()

if __name__ == "__main__":
    sample_text = "한글연습입니다. 칸을 자동으로 채웁니다!"
    
    # 다양한 폰트로 테스트
    print("명조체로 생성 중...")
    make_filled_pdf("hangul_grid_myeongjo.pdf", sample_text, cols=10, rows=15, cell=48, font_size=28, title="명조체 예시", font_name='myeongjo')
    
    print("일본어 고딕으로 생성 중...")
    make_filled_pdf("hangul_grid_kaku.pdf", sample_text, cols=10, rows=15, cell=48, font_size=28, title="카쿠고딕 예시", font_name='heiseiKaku')
    
    print("기본 입력용 PDF 생성 중...")
    make_fillable_pdf("hangul_grid_form.pdf", preset_text="", cols=10, rows=15, cell=48, font_size=28, title="직접 입력용", font_name='myeongjo')
    
    print("PDF 생성 완료!")