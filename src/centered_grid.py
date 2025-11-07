# -*- coding: utf-8 -*-
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import black
import os

def register_system_fonts():
    """시스템에 설치된 한글 폰트들을 등록합니다."""
    font_paths = {
        'malgun': 'C:/Windows/Fonts/malgun.ttf',      # 맑은 고딕
        'malgunbd': 'C:/Windows/Fonts/malgunbd.ttf',  # 맑은 고딕 Bold
        'batang': 'C:/Windows/Fonts/batang.ttc',      # 바탕
        'gulim': 'C:/Windows/Fonts/gulim.ttc',        # 굴림
    }
    
    registered_fonts = {}
    for name, path in font_paths.items():
        if os.path.exists(path):
            try:
                pdfmetrics.registerFont(TTFont(name, path))
                registered_fonts[name] = name
            except:
                pass
    return registered_fonts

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

def draw_centered_text(c, text, x, y, cell_width, cell_height, font_name, font_size):
    """글자를 칸의 정중앙에 배치합니다."""
    c.setFont(font_name, font_size)
    
    # 글자의 실제 너비와 높이 측정
    text_width = c.stringWidth(text, font_name, font_size)
    
    # 폰트의 높이 정보 (대략적으로 font_size의 70%를 글자 높이로 사용)
    text_height = font_size * 0.7
    
    # 칸의 중심점 계산
    center_x = x + cell_width / 2.0
    center_y = y + cell_height / 2.0
    
    # 글자를 중앙에 배치할 좌표 계산
    text_x = center_x - text_width / 2.0
    text_y = center_y - text_height / 2.0
    
    c.drawString(text_x, text_y, text)

def make_centered_pdf(path, text, cols=10, rows=15, cell=48, font_size=28, title="", font_name='malgun'):
    """글자를 각 칸의 정중앙에 배치하는 PDF를 생성합니다."""
    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4
    margin_left = 40
    margin_top = height - 60
    
    # 제목 그리기
    try:
        c.setFont(font_name, 12)
        title_text = f"(  {title} - {font_name} 중앙정렬  )"
    except:
        c.setFont("Helvetica", 12)
        title_text = f"(  {title} - Helvetica 중앙정렬  )"
        font_name = "Helvetica"
        
    c.drawString(margin_left, margin_top + 20, title_text)
    
    # 격자 그리기
    draw_grid(c, margin_left, margin_top, cols, rows, cell, cross=True)
    
    # 글자를 중앙 정렬로 배치
    idx = 0
    for r in range(rows):
        for col in range(cols):
            if idx >= len(text):
                break
            
            # 칸의 왼쪽 위 좌표
            cell_x = margin_left + col * cell
            cell_y = margin_top - (r + 1) * cell
            
            # 글자를 칸의 정중앙에 그리기
            draw_centered_text(c, text[idx], cell_x, cell_y, cell, cell, font_name, font_size)
            idx += 1
            
        if idx >= len(text):
            break
    
    c.showPage()
    c.save()

if __name__ == "__main__":
    print("중앙 정렬 테스트용 PDF 생성 중...")
    
    # 폰트 등록
    registered_fonts = register_system_fonts()
    if not registered_fonts:
        registered_fonts = {'Helvetica': 'Helvetica'}
    
    sample_text = "중앙정렬테스트 한글ABC"
    
    # 각 폰트별로 중앙 정렬된 PDF 생성
    for font_key, font_name in registered_fonts.items():
        filename = f"centered_{font_key}.pdf"
        title = f"{font_key} 중앙정렬"
        print(f"생성 중: {filename}")
        make_centered_pdf(filename, sample_text, cols=6, rows=4, cell=80, font_size=32, title=title, font_name=font_name)
    
    print(f"\n완료! {len(registered_fonts)}개의 중앙정렬 PDF가 생성되었습니다.")
    print("이제 모든 폰트에서 글자가 칸의 정중앙에 배치됩니다!")