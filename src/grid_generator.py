# -*- coding: utf-8 -*-
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import black
import os

# 한글 폰트 등록 (출력용)
def register_system_fonts():
    """시스템에 설치된 한글 폰트들을 등록합니다."""
    font_paths = {
        'malgun': 'C:/Windows/Fonts/malgun.ttf',      # 맑은 고딕
        'malgunbd': 'C:/Windows/Fonts/malgunbd.ttf',  # 맑은 고딕 Bold
        'batang': 'C:/Windows/Fonts/batang.ttc',      # 바탕
        'gulim': 'C:/Windows/Fonts/gulim.ttc',        # 굴림
        'myeongjo': 'HYSMyeongJo-Medium'              # 기본 명조체
    }
    
    registered_fonts = {}
    for name, path in font_paths.items():
        if name == 'myeongjo':
            # CID 폰트 등록
            try:
                pdfmetrics.registerFont(UnicodeCIDFont(path))
                registered_fonts[name] = path
            except:
                pass
        elif os.path.exists(path):
            # TTF 폰트 등록
            try:
                pdfmetrics.registerFont(TTFont(name, path))
                registered_fonts[name] = name
            except:
                pass
    
    # 최소한 하나의 폰트는 있어야 함
    if not registered_fonts:
        pdfmetrics.registerFont(UnicodeCIDFont('HYSMyeongJo-Medium'))
        registered_fonts['myeongjo'] = 'HYSMyeongJo-Medium'
    
    return registered_fonts

def get_font_metrics(c, font_name, font_size):
    """폰트의 실제 메트릭 정보를 가져옵니다."""
    try:
        font = pdfmetrics.getFont(font_name)
        face = font.face
        ascent = face.ascent * font_size / 1000.0
        descent = face.descent * font_size / 1000.0
        return ascent, abs(descent)
    except:
        return font_size * 0.8, font_size * 0.2

def draw_perfectly_centered_text(c, text, cell_left, cell_top, cell_size, font_name, font_size):
    """글자를 칸의 완벽한 정중앙에 배치합니다."""
    c.setFont(font_name, font_size)
    text_width = c.stringWidth(text, font_name, font_size)
    ascent, descent = get_font_metrics(c, font_name, font_size)
    
    cell_center_x = cell_left + cell_size / 2.0
    cell_center_y = cell_top - cell_size / 2.0
    
    text_x = cell_center_x - text_width / 2.0
    text_y = cell_center_y - ascent / 2.0 + descent / 2.0
    
    c.drawString(text_x, text_y, text)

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
    
    # 사용할 폰트 설정
    available_fonts = register_system_fonts()
    if font_name not in available_fonts:
        font_name = list(available_fonts.keys())[0]  # 첫 번째 사용 가능한 폰트
    selected_font = available_fonts[font_name]
    
    c.setFont(selected_font, 12)
    c.drawString(margin_left, margin_top + 20, f"(  {title} - {font_name}  )")
    draw_grid(c, margin_left, margin_top, cols, rows, cell, cross=True)
    
    idx = 0
    for r in range(rows):
        for col in range(cols):
            if idx >= len(text):
                break
            cell_left = margin_left + col * cell
            cell_top = margin_top - r * cell
            draw_perfectly_centered_text(c, text[idx], cell_left, cell_top, cell, selected_font, font_size)
            idx += 1
        if idx >= len(text):
            break
    c.showPage()
    c.save()

def make_fillable_pdf(path, preset_text="", cols=10, rows=15, cell=48, font_size=20, title="", font_name='malgun'):
    """각 칸을 입력 가능한 1자짜리 폼 필드로 만드는 PDF."""
    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4
    margin_left = 40
    margin_top = height - 60
    
    # 사용할 폰트 설정
    available_fonts = register_system_fonts()
    if font_name not in available_fonts:
        font_name = list(available_fonts.keys())[0]
    selected_font = available_fonts[font_name]
    
    c.setFont(selected_font, 12)
    c.drawString(margin_left, margin_top + 20, f"(  {title} - {font_name} 입력용  )")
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
    sample_text = " 동해 물과 백두산이 마르고 닳도록 하느님이 보우하사 우리나라 만세. 무궁화 삼천리 화려 강산대한 사람, 대한으로 길이 보전하세."
    
    print("사용 가능한 폰트 확인 중...")
    available_fonts = register_system_fonts()
    print(f"등록된 폰트: {list(available_fonts.keys())}")
    
    # 다양한 폰트로 PDF 생성
    for font_name in available_fonts.keys():
        print(f"\n{font_name} 폰트로 생성 중...")
        make_filled_pdf(f"hangul_grid_{font_name}.pdf", sample_text, 
                       cols=10, rows=15, cell=48, font_size=28, 
                       title=f"{font_name} 예시", font_name=font_name)
        print(f"✓ hangul_grid_{font_name}.pdf 생성 완료")
    
    # 입력용 PDF (기본 폰트)
    default_font = list(available_fonts.keys())[0]
    print(f"\n입력용 PDF 생성 중 ({default_font} 폰트)...")
    make_fillable_pdf("hangul_grid_form.pdf", preset_text="", 
                     cols=10, rows=15, cell=48, font_size=28, 
                     title="직접 입력용", font_name=default_font)
    print("✓ hangul_grid_form.pdf 생성 완료")
    
    print(f"\n🎉 모든 PDF 생성 완료! ({len(available_fonts) + 1}개 파일)")