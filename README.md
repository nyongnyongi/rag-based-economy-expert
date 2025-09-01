나만의 경제분석 전문가팀

Ollama 로컬 모델을 사용하여 Word 문서를 분석하고 경제 데이터에 대한 질문에 답변하는 RAG(Retrieval-Augmented Generation) 시스템 제작 실습입니다.

주요 기능

- Word 문서 처리: .docx 파일 업로드 및 자동 분석
- RAG 시스템: 문서 기반 질의응답 시스템
- Agentic workflow 모드: 3명의 전문가(데이터 분석가, 경제학 교수, 금융 전략가)가 협력하여 답변
- 단일 분석가 모드: 경제분석가 한 명이 답변
- 실시간 채팅: 대화형 인터페이스로 자연스러운 질의응답
- 로컬 AI: Ollama를 사용한 완전 로컬 처리로 데이터 보안 보장

기술 스택

- 백엔드: Python, LangChain, FAISS
- AI 모델: Ollama (exaone3.5:latest, mxbai-embed-large:latest)
- 웹 인터페이스: Streamlit
- 문서 처리: Docx2txtLoader
- 벡터 저장소: FAISS

설치 요구사항

1. Python 환경
- Python 3.8 이상
- pip 패키지 관리자

2. Ollama 설치
```bash
# Windows (WSL2 또는 Git Bash)
curl -fsSL https://ollama.ai/install.sh | sh

# macOS
curl -fsSL https://ollama.ai/install.sh | sh

# Linux
curl -fsSL https://ollama.ai/install.sh | sh
```

3. 필요한 모델 다운로드
```bash
# Ollama 서버 시작
ollama serve

# 필요한 모델 다운로드
ollama pull exaone3.5:latest
ollama pull mxbai-embed-large:latest
```

설치 방법

1. 저장소 클론
```bash
git clone <repository-url>
cd economic-analyst-team
```

2. 가상환경 생성 및 활성화
```bash
# 가상환경 생성
python -m venv venv

# 가상환경 활성화
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

3. 패키지 설치
```bash
pip install -r requirements.txt
```

실행 방법

1. Ollama 서버 시작
```bash
ollama serve
```

2. 웹 애플리케이션 실행
```bash
streamlit run app.py
```

3. 브라우저에서 접속
```
http://localhost:8501
```

사용 방법

1. 문서 업로드
- 사이드바에서 Word 문서(.docx) 파일을 선택
- "문서 분석 시작" 버튼 클릭
- 처리 진행 상황 확인

2. 분석 모드 선택
- 단일 분석가 모드: 경제분석가 한 명이 답변
- Agentic Workflow 모드: 데이터 분석가, 경제학 교수, 금융 전략가가 협력

3. 질문하기
- 채팅 인터페이스에서 경제 데이터에 대한 질문 입력
- 실시간으로 전문가 수준의 분석 답변 받기

설정 옵션

문서 처리 설정
- 청크 크기: 800자 (경제 문서에 최적화)
- 청크 겹침: 150자
- 검색 문서 수: 4개
- Temperature: 0.1 (결정적인 응답)

검색 설정
- 검색 타입: 유사도 기반
- 관련성 임계값: 0.7
- 최대 검색 문서: 4개

문제 해결

Ollama 서버 연결 오류
```bash
# Ollama 서버 상태 확인
ollama list

# 서버 재시작
ollama serve
```

모델 설치 오류
```bash
# 모델 목록 확인
ollama list

# 모델 재설치
ollama pull exaone3.5:latest
ollama pull mxbai-embed-large:latest
```

패키지 설치 오류
```bash
# pip 업그레이드
pip install --upgrade pip

# 패키지 재설치
pip install -r requirements.txt --force-reinstall
```

프로젝트 구조

```
economic-analyst-team/
├── app.py                 # Streamlit 웹 애플리케이션
├── economic_analyst.py    # 백엔드 로직 (RAG 시스템)
├── requirements.txt       # 필요한 패키지 목록
├── README.md             # 프로젝트 설명서
└── venv/                 # 가상환경 (생성됨)
```

기여하기

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다. 자세한 내용은 `LICENSE` 파일을 참조하세요.

