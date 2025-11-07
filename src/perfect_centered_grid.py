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

def get_font_metrics(c, font_name, font_size):
    """폰트의 실제 메트릭 정보를 가져옵니다."""
    try:
        # reportlab의 폰트 메트릭 정보 가져오기
        font = pdfmetrics.getFont(font_name)
        face = font.face
        
        # 폰트의 실제 높이 정보
        ascent = face.ascent * font_size / 1000.0  # 베이스라인 위쪽 높이
        descent = face.descent * font_size / 1000.0  # 베이스라인 아래쪽 높이 (음수)
        
        return ascent, abs(descent)
    except:
        # 기본값 사용
        return font_size * 0.8, font_size * 0.2

def draw_perfectly_centered_text(c, text, cell_left, cell_top, cell_size, font_name, font_size):
    """글자를 칸의 완벽한 정중앙에 배치합니다."""
    c.setFont(font_name, font_size)
    
    # 글자의 실제 너비 측정
    text_width = c.stringWidth(text, font_name, font_size)
    
    # 폰트의 실제 높이 정보 가져오기
    ascent, descent = get_font_metrics(c, font_name, font_size)
    text_height = ascent + descent
    
    # 칸의 정중앙 좌표 계산
    cell_center_x = cell_left + cell_size / 2.0
    cell_center_y = cell_top - cell_size / 2.0  # Y축은 위에서 아래로
    
    # 텍스트를 완벽한 중앙에 배치할 좌표 계산
    text_x = cell_center_x - text_width / 2.0
    text_y = cell_center_y - ascent / 2.0 + descent / 2.0
    
    c.drawString(text_x, text_y, text)

def make_perfect_centered_pdf(path, text, cols=10, rows=15, cell=48, font_size=28, title="", font_name='malgun'):
    """글자를 격자 칸의 완벽한 정중앙에 배치하는 PDF를 생성합니다."""
    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4
    margin_left = 40
    margin_top = height - 60
    
    # 제목 그리기
    try:
        c.setFont(font_name, 12)
        title_text = f"(  {title} - {font_name} 완벽중앙정렬  )"
    except:
        c.setFont("Helvetica", 12)
        title_text = f"(  {title} - Helvetica 완벽중앙정렬  )"
        font_name = "Helvetica"
        
    c.drawString(margin_left, margin_top + 20, title_text)
    
    # 격자 그리기
    draw_grid(c, margin_left, margin_top, cols, rows, cell, cross=True)
    
    # 글자를 완벽한 중앙 정렬로 배치
    idx = 0
    for r in range(rows):
        for col in range(cols):
            if idx >= len(text):
                break
            
            # 칸의 왼쪽 위 좌표
            cell_left = margin_left + col * cell
            cell_top = margin_top - r * cell
            
            # 글자를 칸의 완벽한 정중앙에 그리기
            draw_perfectly_centered_text(c, text[idx], cell_left, cell_top, cell, font_name, font_size)
            idx += 1
            
        if idx >= len(text):
            break
    
    c.showPage()
    c.save()

def make_fillable_centered_pdf(path, preset_text="", cols=10, rows=15, cell=48, font_size=20, title="", font_name='malgun'):
    """입력 가능한 폼 필드를 가진 PDF를 생성합니다 (중앙정렬)."""
    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4
    margin_left = 40
    margin_top = height - 60
    
    try:
        c.setFont(font_name, 12)
        title_text = f"(  {title} - {font_name} 입력용  )"
    except:
        c.setFont("Helvetica", 12)
        title_text = f"(  {title} - Helvetica 입력용  )"
        
    c.drawString(margin_left, margin_top + 20, title_text)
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
                fontName="Helvetica",  # AcroForm은 표준 폰트만 지원
                fontSize=font_size,
                borderWidth=0,
                textColor=black,
                fillColor=None,
                forceBorder=False
            )
    c.showPage()
    c.save()

if __name__ == "__main__":
    print("완벽한 중앙정렬 PDF 생성 중...")
    
    # 폰트 등록
    registered_fonts = register_system_fonts()
    if not registered_fonts:
        registered_fonts = {'Helvetica': 'Helvetica'}
    
    sample_text = "완벽중앙정렬테스트한글"
    
    # 각 폰트별로 완벽한 중앙정렬 PDF 생성
    for font_key, font_name in registered_fonts.items():
        # 출력용 PDF
        filename1 = f"perfect_{font_key}_filled.pdf"
        title1 = f"{font_key} 완벽중앙"
        print(f"생성 중: {filename1}")
        make_perfect_centered_pdf(filename1, sample_text, cols=10, rows=15, cell=48, font_size=28, title=title1, font_name=font_name)
        
        # 입력용 PDF
        filename2 = f"perfect_{font_key}_form.pdf"
        title2 = f"{font_key} 입력용"
        print(f"생성 중: {filename2}")
        make_fillable_centered_pdf(filename2, preset_text="", cols=10, rows=15, cell=48, font_size=28, title=title2, font_name=font_name)
    
    print(f"\n완료! 총 {len(registered_fonts) * 2}개의 완벽 중앙정렬 PDF가 생성되었습니다.")
    print("📍 이제 글자가 격자 칸의 정확한 가로/세로 중앙에 배치됩니다!")