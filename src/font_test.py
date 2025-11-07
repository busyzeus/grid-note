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
        'dotum': 'C:/Windows/Fonts/dotum.ttc',        # 돋움
        'gungsuh': 'C:/Windows/Fonts/gungsuh.ttc',    # 궁서
    }
    
    registered_fonts = {}
    
    for name, path in font_paths.items():
        if os.path.exists(path):
            try:
                pdfmetrics.registerFont(TTFont(name, path))
                registered_fonts[name] = name
                print(f"✓ {name} 폰트 등록 성공: {path}")
            except Exception as e:
                print(f"✗ {name} 폰트 등록 실패: {e}")
        else:
            print(f"✗ {name} 폰트 파일 없음: {path}")
    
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

def make_filled_pdf(path, text, cols=10, rows=15, cell=48, font_size=28, title="", font_name='malgun'):
    """입력한 한글을 칸에 자동 줄바꿈하며 출력하는 PDF."""
    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4
    margin_left = 40
    margin_top = height - 60
    
    try:
        c.setFont(font_name, 12)
    except:
        c.setFont("Helvetica", 12)
        
    c.drawString(margin_left, margin_top + 20, f"(  {title} - {font_name}  )")
    draw_grid(c, margin_left, margin_top, cols, rows, cell, cross=True)
    
    try:
        c.setFont(font_name, font_size)
    except:
        c.setFont("Helvetica", font_size)
        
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

if __name__ == "__main__":
    print("시스템 폰트 확인 중...")
    registered_fonts = register_system_fonts()
    
    if not registered_fonts:
        print("시스템 폰트를 찾을 수 없습니다. 기본 폰트를 사용합니다.")
        registered_fonts = {'Helvetica': 'Helvetica'}
    
    sample_text = "한글폰트테스트입니다 ABC123"
    
    print(f"\n{len(registered_fonts)}개 폰트로 PDF 생성 중...")
    
    for font_key, font_name in registered_fonts.items():
        filename = f"font_test_{font_key}.pdf"
        title = f"{font_key} 폰트 테스트"
        print(f"생성 중: {filename}")
        make_filled_pdf(filename, sample_text, cols=8, rows=5, cell=60, font_size=24, title=title, font_name=font_name)
    
    print(f"\n완료! {len(registered_fonts)}개의 PDF 파일이 생성되었습니다.")