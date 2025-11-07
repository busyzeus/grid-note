// 한글 연습장 생성기 - JavaScript 버전

class GridGenerator {
    constructor() {
        this.canvas = document.getElementById('previewCanvas');
        this.ctx = this.canvas.getContext('2d');
    }

    // 격자 그리기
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
            this.ctx.strokeStyle = '#ccc';
            this.ctx.lineWidth = 0.5;
            this.ctx.setLineDash([3, 3]); // 더 명확한 점선 패턴

            for (let row = 0; row < rows; row++) {
                for (let col = 0; col < cols; col++) {
                    const centerX = x + col * cellSize + cellSize / 2;
                    const centerY = y + row * cellSize + cellSize / 2;
                    const crossSize = cellSize / 4; // 십자 크기를 좀 더 크게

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

            // 선 스타일 리셋
            this.ctx.setLineDash([]);
            this.ctx.strokeStyle = '#000';
            this.ctx.lineWidth = 1;
        }
    }

    // 텍스트 크기 측정
    measureText(text, font) {
        this.ctx.font = font;
        return this.ctx.measureText(text);
    }

    // 완벽한 중앙 정렬로 텍스트 그리기
    drawCenteredText(text, cellX, cellY, cellSize, font) {
        this.ctx.font = font;
        this.ctx.fillStyle = '#000';
        this.ctx.textAlign = 'center';
        this.ctx.textBaseline = 'middle';

        const centerX = cellX + cellSize / 2;
        const centerY = cellY + cellSize / 2;

        this.ctx.fillText(text, centerX, centerY);
    }

    // 미리보기 생성
    generatePreview() {
        const text = document.getElementById('textInput').value;
        const cols = parseInt(document.getElementById('cols').value);
        const rows = parseInt(document.getElementById('rows').value);
        const cellSize = parseInt(document.getElementById('cellSize').value);
        const fontSize = parseInt(document.getElementById('fontSize').value);
        const fontFamily = document.getElementById('fontFamily').value;
        const title = document.getElementById('title').value;

        // 캔버스 크기 설정
        const margin = 40;
        const titleHeight = 40;
        this.canvas.width = cols * cellSize + margin * 2;
        this.canvas.height = rows * cellSize + margin * 2 + titleHeight;

        // 배경 지우기
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
        this.ctx.fillStyle = 'white';
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);

        // 제목 그리기
        if (title) {
            this.ctx.font = `12px ${fontFamily}`;
            this.ctx.fillStyle = '#000';
            this.ctx.textAlign = 'left';
            this.ctx.textBaseline = 'top';
            this.ctx.fillText(`(  ${title} - ${fontFamily}  )`, margin, margin);
        }

        // 격자 그리기
        const gridY = margin + titleHeight;
        this.drawGrid(margin, gridY, cols, rows, cellSize, true);

        // 텍스트 배치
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

        // 미리보기 표시
        this.canvas.style.display = 'block';
        document.getElementById('previewText').style.display = 'none';
        document.getElementById('downloadBtn').disabled = false;
    }

    // PDF 생성 및 다운로드 (한글 지원 버전)
    async generatePDF() {
        const title = document.getElementById('title').value;

        try {
            // 캔버스를 이미지로 변환
            const canvas = this.canvas;
            const imgData = canvas.toDataURL('image/png', 1.0);

            // PDF-lib 사용 (한글 지원)
            const { PDFDocument, rgb } = PDFLib;
            const pdfDoc = await PDFDocument.create();

            // 캔버스 크기에 맞는 PDF 페이지 생성
            const page = pdfDoc.addPage([canvas.width, canvas.height]);

            // 이미지를 PDF에 삽입
            const pngImage = await pdfDoc.embedPng(imgData);
            page.drawImage(pngImage, {
                x: 0,
                y: 0,
                width: canvas.width,
                height: canvas.height,
            });

            // PDF 바이트 생성
            const pdfBytes = await pdfDoc.save();

            // 다운로드
            const blob = new Blob([pdfBytes], { type: 'application/pdf' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            const filename = title ? `${title}_한글연습장.pdf` : '한글연습장.pdf';
            a.href = url;
            a.download = filename;
            a.click();
            URL.revokeObjectURL(url);

        } catch (error) {
            console.error('PDF 생성 오류:', error);
            // 폴백: 기본 jsPDF 방식
            await this.generatePDFLegacy();
        }
    }

    // 폴백용 기존 PDF 생성 방식
    async generatePDFLegacy() {
        const canvas = this.canvas;
        const imgData = canvas.toDataURL('image/png', 1.0);

        const { jsPDF } = window.jspdf;
        const pdf = new jsPDF('p', 'pt', [canvas.width, canvas.height]);

        pdf.addImage(imgData, 'PNG', 0, 0, canvas.width, canvas.height);

        const title = document.getElementById('title').value;
        const filename = title ? `${title}_한글연습장.pdf` : '한글연습장.pdf';
        pdf.save(filename);
    }
}

// 전역 인스턴스 생성
const generator = new GridGenerator();

// 전역 함수들
function generatePreview() {
    document.getElementById('loading').style.display = 'block';
    document.getElementById('previewCanvas').style.display = 'none';
    
    setTimeout(() => {
        generator.generatePreview();
        document.getElementById('loading').style.display = 'none';
    }, 100);
}

async function downloadPDF() {
    document.getElementById('loading').style.display = 'block';
    
    try {
        await generator.generatePDF();
    } catch (error) {
        console.error('PDF 생성 오류:', error);
        alert('PDF 생성 중 오류가 발생했습니다.');
    }
    
    document.getElementById('loading').style.display = 'none';
}

// 실시간 미리보기 업데이트
document.getElementById('textInput').addEventListener('input', () => {
    if (document.getElementById('previewCanvas').style.display !== 'none') {
        generatePreview();
    }
});

// 설정 변경 시 미리보기 업데이트
['cols', 'rows', 'cellSize', 'fontSize', 'fontFamily'].forEach(id => {
    document.getElementById(id).addEventListener('change', () => {
        if (document.getElementById('previewCanvas').style.display !== 'none') {
            generatePreview();
        }
    });
});