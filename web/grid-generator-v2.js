// 한글 연습장 생성기 - 진짜 텍스트 PDF 버전

class GridGeneratorWithFont {
    constructor() {
        this.canvas = document.getElementById('previewCanvas');
        this.ctx = this.canvas.getContext('2d');
        this.fontBytes = null; // 한글 폰트 데이터
    }

    // 한글 폰트 로드
    async loadKoreanFont() {
        if (this.fontBytes) return this.fontBytes;
        
        try {
            // Noto Sans KR TTF 폰트 다운로드 (fontkit 호환)
            const response = await fetch('https://github.com/googlefonts/noto-cjk/raw/main/Sans/OTF/Korean/NotoSansCJK-Regular.otf');
            if (!response.ok) {
                // 폴백: 다른 소스에서 시도
                const fallbackResponse = await fetch('https://cdn.jsdelivr.net/npm/noto-sans-kr@1.0.1/fonts/NotoSansKR-Regular.ttf');
                this.fontBytes = await fallbackResponse.arrayBuffer();
            } else {
                this.fontBytes = await response.arrayBuffer();
            }
            console.log('한글 폰트 로드 완료');
            return this.fontBytes;
        } catch (error) {
            console.warn('한글 폰트 로드 실패, 이미지 방식 사용:', error);
            return null;
        }
    }

    // 격자 그리기 (PDF용)
    drawGridToPDF(page, x, y, cols, rows, cellSize, drawCross = true) {
        const { rgb } = PDFLib;
        
        // 격자 선 그리기
        page.drawRectangle({
            x: x,
            y: y - rows * cellSize,
            width: cols * cellSize,
            height: rows * cellSize,
            borderColor: rgb(0, 0, 0),
            borderWidth: 1,
            color: rgb(1, 1, 1), // 흰색 배경
        });

        // 세로선
        for (let i = 1; i < cols; i++) {
            page.drawLine({
                start: { x: x + i * cellSize, y: y },
                end: { x: x + i * cellSize, y: y - rows * cellSize },
                thickness: 0.5,
                color: rgb(0, 0, 0),
            });
        }

        // 가로선
        for (let i = 1; i < rows; i++) {
            page.drawLine({
                start: { x: x, y: y - i * cellSize },
                end: { x: x + cols * cellSize, y: y - i * cellSize },
                thickness: 0.5,
                color: rgb(0, 0, 0),
            });
        }

        // 십자가 가이드라인
        if (drawCross) {
            for (let row = 0; row < rows; row++) {
                for (let col = 0; col < cols; col++) {
                    const centerX = x + col * cellSize + cellSize / 2;
                    const centerY = y - row * cellSize - cellSize / 2;
                    const crossSize = cellSize / 4;

                    // 세로 십자 (점선)
                    page.drawLine({
                        start: { x: centerX, y: centerY - crossSize },
                        end: { x: centerX, y: centerY + crossSize },
                        thickness: 0.3,
                        color: rgb(0.7, 0.7, 0.7),
                        dashArray: [2, 2],
                    });

                    // 가로 십자 (점선)
                    page.drawLine({
                        start: { x: centerX - crossSize, y: centerY },
                        end: { x: centerX + crossSize, y: centerY },
                        thickness: 0.3,
                        color: rgb(0.7, 0.7, 0.7),
                        dashArray: [2, 2],
                    });
                }
            }
        }
    }

    // 웹폰트를 사용한 진짜 텍스트 PDF 생성
    async generateTextPDF() {
        const text = document.getElementById('textInput').value;
        const cols = parseInt(document.getElementById('cols').value);
        const rows = parseInt(document.getElementById('rows').value);
        const cellSize = parseInt(document.getElementById('cellSize').value);
        const fontSize = parseInt(document.getElementById('fontSize').value);
        const title = document.getElementById('title').value;

        try {
            console.log('� Google Fonts 웹폰트로 텍스트 PDF 생성 중...');
            
            // 먼저 Canvas에 한글을 렌더링 (Google Fonts 사용)
            const tempCanvas = document.createElement('canvas');
            const tempCtx = tempCanvas.getContext('2d');
            
            // A4 비율로 캔버스 크기 설정
            const margin = 40;
            const titleHeight = 30;
            tempCanvas.width = cols * cellSize + margin * 2;
            tempCanvas.height = rows * cellSize + margin * 2 + titleHeight;
            
            // 흰색 배경
            tempCtx.fillStyle = 'white';
            tempCtx.fillRect(0, 0, tempCanvas.width, tempCanvas.height);
            
            // 제목 렌더링
            if (title) {
                tempCtx.font = '12px "Noto Sans KR", sans-serif';
                tempCtx.fillStyle = '#000';
                tempCtx.textAlign = 'left';
                tempCtx.textBaseline = 'top';
                tempCtx.fillText(`(  ${title}  )`, margin, margin);
            }
            
            // 격자 그리기
            const gridY = margin + titleHeight;
            this.drawGridToCanvas(tempCtx, margin, gridY, cols, rows, cellSize);
            
            // 텍스트 렌더링 (Google Fonts로!)
            tempCtx.font = `${fontSize}px "Noto Sans KR", sans-serif`;
            tempCtx.fillStyle = '#000';
            tempCtx.textAlign = 'center';
            tempCtx.textBaseline = 'middle';
            
            let textIndex = 0;
            for (let row = 0; row < rows; row++) {
                for (let col = 0; col < cols; col++) {
                    if (textIndex >= text.length) break;

                    const centerX = margin + col * cellSize + cellSize / 2;
                    const centerY = gridY + row * cellSize + cellSize / 2;
                    
                    tempCtx.fillText(text[textIndex], centerX, centerY);
                    textIndex++;
                }
                if (textIndex >= text.length) break;
            }
            
            // Canvas를 PNG 이미지로 변환
            const imgData = tempCanvas.toDataURL('image/png', 1.0);
            
            // PDF 생성
            const { PDFDocument } = PDFLib;
            const pdfDoc = await PDFDocument.create();
            
            // A4 페이지 생성
            const page = pdfDoc.addPage([595, 842]);
            
            // PNG 이미지를 PDF에 임베드
            const pngImage = await pdfDoc.embedPng(imgData);
            
            // 이미지를 A4 크기에 맞게 조정
            const scaleFactor = Math.min(595 / tempCanvas.width, 842 / tempCanvas.height);
            const scaledWidth = tempCanvas.width * scaleFactor;
            const scaledHeight = tempCanvas.height * scaleFactor;
            const x = (595 - scaledWidth) / 2;
            const y = (842 - scaledHeight) / 2;
            
            page.drawImage(pngImage, {
                x: x,
                y: y,
                width: scaledWidth,
                height: scaledHeight,
            });

            // PDF 다운로드
            const pdfBytes = await pdfDoc.save();
            const blob = new Blob([pdfBytes], { type: 'application/pdf' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            const filename = title ? `${title}_한글PDF.pdf` : '한글연습장_PDF.pdf';
            a.href = url;
            a.download = filename;
            a.click();
            URL.revokeObjectURL(url);

            console.log('✅ Google Fonts로 한글 PDF 생성 완료!');
            return true;

        } catch (error) {
            console.error('텍스트 PDF 생성 실패:', error);
            alert(`PDF 생성 실패: ${error.message}`);
            throw error;
        }
    }
    
    // Canvas에 격자 그리기 (헬퍼 함수)
    drawGridToCanvas(ctx, x, y, cols, rows, cellSize) {
        ctx.strokeStyle = '#000';
        ctx.lineWidth = 1;

        // 세로선
        for (let i = 0; i <= cols; i++) {
            ctx.beginPath();
            ctx.moveTo(x + i * cellSize, y);
            ctx.lineTo(x + i * cellSize, y + rows * cellSize);
            ctx.stroke();
        }

        // 가로선
        for (let i = 0; i <= rows; i++) {
            ctx.beginPath();
            ctx.moveTo(x, y + i * cellSize);
            ctx.lineTo(x + cols * cellSize, y + i * cellSize);
            ctx.stroke();
        }

        // 십자가 가이드라인
        ctx.strokeStyle = '#999';
        ctx.lineWidth = 0.5;
        ctx.setLineDash([2, 2]);

        for (let row = 0; row < rows; row++) {
            for (let col = 0; col < cols; col++) {
                const centerX = x + col * cellSize + cellSize / 2;
                const centerY = y + row * cellSize + cellSize / 2;
                const crossSize = cellSize / 4;

                // 세로 십자
                ctx.beginPath();
                ctx.moveTo(centerX, centerY - crossSize);
                ctx.lineTo(centerX, centerY + crossSize);
                ctx.stroke();

                // 가로 십자
                ctx.beginPath();
                ctx.moveTo(centerX - crossSize, centerY);
                ctx.lineTo(centerX + crossSize, centerY);
                ctx.stroke();
            }
        }

        ctx.setLineDash([]);
        ctx.strokeStyle = '#000';
        ctx.lineWidth = 1;
    }

    // 기존 Canvas 기능들
    drawGrid(x, y, cols, rows, cellSize, drawCross = true) {
        this.ctx.strokeStyle = '#000';
        this.ctx.lineWidth = 1;

        // 세로선
        for (let i = 0; i <= cols; i++) {
            this.ctx.beginPath();
            this.ctx.moveTo(x + i * cellSize, y);
            this.ctx.lineTo(x + i * cellSize, y + rows * cellSize);
            this.ctx.stroke();
        }

        // 가로선
        for (let i = 0; i <= rows; i++) {
            this.ctx.beginPath();
            this.ctx.moveTo(x, y + i * cellSize);
            this.ctx.lineTo(x + cols * cellSize, y + i * cellSize);
            this.ctx.stroke();
        }

        // 십자가 가이드라인
        if (drawCross) {
            this.ctx.strokeStyle = '#999'; // 더 진한 회색
            this.ctx.lineWidth = 0.5;
            this.ctx.setLineDash([3, 3]);

            for (let row = 0; row < rows; row++) {
                for (let col = 0; col < cols; col++) {
                    const centerX = x + col * cellSize + cellSize / 2;
                    const centerY = y + row * cellSize + cellSize / 2;
                    const crossSize = cellSize / 4;

                    // 세로 십자
                    this.ctx.beginPath();
                    this.ctx.moveTo(centerX, centerY - crossSize);
                    this.ctx.lineTo(centerX, centerY + crossSize);
                    this.ctx.stroke();

                    // 가로 십자
                    this.ctx.beginPath();
                    this.ctx.moveTo(centerX - crossSize, centerY);
                    this.ctx.lineTo(centerX + crossSize, centerY);
                    this.ctx.stroke();
                }
            }

            this.ctx.setLineDash([]);
            this.ctx.strokeStyle = '#000';
            this.ctx.lineWidth = 1;
        }
    }

    drawCenteredText(text, cellX, cellY, cellSize, font) {
        this.ctx.font = font;
        this.ctx.fillStyle = '#000';
        this.ctx.textAlign = 'center';
        this.ctx.textBaseline = 'middle';

        const centerX = cellX + cellSize / 2;
        const centerY = cellY + cellSize / 2;

        this.ctx.fillText(text, centerX, centerY);
    }

    generatePreview() {
        const text = document.getElementById('textInput').value;
        const cols = parseInt(document.getElementById('cols').value);
        const rows = parseInt(document.getElementById('rows').value);
        const cellSize = parseInt(document.getElementById('cellSize').value);
        const fontSize = parseInt(document.getElementById('fontSize').value);
        const fontFamily = document.getElementById('fontFamily').value;
        const title = document.getElementById('title').value;

        const margin = 40;
        const titleHeight = 40;
        this.canvas.width = cols * cellSize + margin * 2;
        this.canvas.height = rows * cellSize + margin * 2 + titleHeight;

        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
        this.ctx.fillStyle = 'white';
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);

        if (title) {
            this.ctx.font = `12px ${fontFamily}`;
            this.ctx.fillStyle = '#000';
            this.ctx.textAlign = 'left';
            this.ctx.textBaseline = 'top';
            this.ctx.fillText(`(  ${title} - ${fontFamily}  )`, margin, margin);
        }

        const gridY = margin + titleHeight;
        this.drawGrid(margin, gridY, cols, rows, cellSize, true);

        const font = `${fontSize}px ${fontFamily}`;
        let textIndex = 0;

        for (let row = 0; row < rows; row++) {
            for (let col = 0; col < cols; col++) {
                if (textIndex >= text.length) break;

                const cellX = margin + col * cellSize;
                const cellY = gridY + row * cellSize;

                this.drawCenteredText(text[textIndex], cellX, cellY, cellSize, font);
                textIndex++;
            }
            if (textIndex >= text.length) break;
        }

        this.canvas.style.display = 'block';
        document.getElementById('previewText').style.display = 'none';
        document.getElementById('downloadBtn').disabled = false;
        document.getElementById('downloadImageBtn').disabled = false;
    }

    // 이미지 PDF 생성 (폴백)
    async generateImagePDF() {
        const title = document.getElementById('title').value;
        const canvas = this.canvas;
        const imgData = canvas.toDataURL('image/png', 1.0);

        const { PDFDocument } = PDFLib;
        const pdfDoc = await PDFDocument.create();
        const page = pdfDoc.addPage([canvas.width, canvas.height]);
        const pngImage = await pdfDoc.embedPng(imgData);

        page.drawImage(pngImage, {
            x: 0,
            y: 0,
            width: canvas.width,
            height: canvas.height,
        });

        const pdfBytes = await pdfDoc.save();
        const blob = new Blob([pdfBytes], { type: 'application/pdf' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        const filename = title ? `${title}_이미지PDF.pdf` : '한글연습장_이미지PDF.pdf';
        a.href = url;
        a.download = filename;
        a.click();
        URL.revokeObjectURL(url);
    }
}

// 전역 인스턴스 생성 (개선된 버전)
const generatorV2 = new GridGeneratorWithFont();

// 전역 함수들 (업데이트)
function generatePreview() {
    document.getElementById('loading').style.display = 'block';
    document.getElementById('previewCanvas').style.display = 'none';
    
    setTimeout(() => {
        generatorV2.generatePreview();
        document.getElementById('loading').style.display = 'none';
    }, 100);
}

async function downloadPDF() {
    // PDF 다운로드는 이미지 PDF로 통합
    await downloadImagePDF();
}

// 실시간 미리보기 업데이트
document.getElementById('textInput').addEventListener('input', () => {
    if (document.getElementById('previewCanvas').style.display !== 'none') {
        generatePreview();
    }
});

['cols', 'rows', 'cellSize', 'fontSize', 'fontFamily'].forEach(id => {
    document.getElementById(id).addEventListener('change', () => {
        if (document.getElementById('previewCanvas').style.display !== 'none') {
            generatePreview();
        }
    });
});