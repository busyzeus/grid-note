# Grid Note - 한글 연습장 생성기

한글 연습을 위한 격자 PDF를 생성하는 파이썬 프로젝트입니다.

## 기능
- 한글 텍스트를 격자에 자동 배치하여 PDF 생성
- 직접 입력 가능한 폼 필드가 있는 PDF 생성
- 격자와 십자가 가이드라인 제공

## 폴더 구조
- `src/` : 소스 코드
- `tests/` : 테스트 코드

## 시작하기

1. 가상환경 활성화: `.\venv\Scripts\Activate.ps1`
2. 필요한 패키지 설치: `pip install -r requirements.txt`
3. 프로젝트 실행: `python src/grid_generator.py`

## 사용법
- `grid_generator.py`를 실행하면 두 개의 PDF가 생성됩니다:
  - `hangul_grid_filled.pdf`: 예시 텍스트가 자동 배치된 연습장
  - `hangul_grid_form.pdf`: 직접 입력 가능한 빈 연습장
