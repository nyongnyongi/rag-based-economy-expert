# app.py
# Streamlit을 활용한 나만의 경제분석 전문가팀 웹 애플리케이션 - Ollama 로컬 모델 사용 버전

import streamlit as st # type: ignore
from economic_analyst import (
    load_word, split_documents, create_vectorstore, 
    create_ollama_llm, create_analyst_chain, ask_analyst,
    process_word_document
)
import requests # type: ignore
import time

# 페이지 설정
st.set_page_config(
    page_title="나만의 경제분석 전문가팀",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS 스타일링
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sidebar-section {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 1rem;
    }
    .status-success {
        color: #28a745;
        font-weight: bold;
    }
    .status-error {
        color: #dc3545;
        font-weight: bold;
    }
    .status-warning {
        color: #ffc107;
        font-weight: bold;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 1rem;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
    }
    .assistant-message {
        background-color: #f3e5f5;
        border-left: 4px solid #9c27b0;
    }
    .footer {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        margin-top: 2rem;
        font-size: 0.9rem;
    }
    .progress-container {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def check_ollama_connection():
    """Ollama 서버 연결 상태 확인"""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            return True, "연결됨"
        else:
            return False, f"서버 응답 오류: {response.status_code}"
    except requests.exceptions.RequestException as e:
        return False, f"연결 실패: {str(e)}"

def check_model_availability():
    """필요한 모델 설치 여부 확인"""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            model_names = [model["name"] for model in models]
            
            required_models = ["exaone3.5:latest", "mxbai-embed-large:latest"]
            missing_models = []
            
            for model in required_models:
                if model not in model_names:
                    missing_models.append(model)
            
            if not missing_models:
                return True, "모든 모델 설치됨"
            else:
                return False, f"누락된 모델: {', '.join(missing_models)}"
        else:
            return False, "모델 정보 조회 실패"
    except requests.exceptions.RequestException as e:
        return False, f"연결 오류: {str(e)}"

def process_word_document_with_progress(uploaded_file):
    """진행 상황을 표시하며 Word 문서를 처리하는 함수"""
    try:
        # 진행 상황 컨테이너
        progress_container = st.container()
        
        with progress_container:
            st.markdown('<div class="progress-container">', unsafe_allow_html=True)
            st.subheader("📄 문서 처리 진행 상황")
            
            # 진행률 바
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # 1단계: Word 파일 로드
            status_text.text("1/5: Word 파일 로드 중...")
            documents = load_word(uploaded_file)
            progress_bar.progress(20)
            time.sleep(0.5)
            
            # 2단계: 문서 분할
            status_text.text("2/5: 문서를 청크로 분할 중...")
            chunks = split_documents(documents)
            progress_bar.progress(40)
            time.sleep(0.5)
            
            # 3단계: 벡터 저장소 생성
            status_text.text("3/5: 벡터 저장소 생성 중...")
            vectorstore = create_vectorstore(chunks)
            progress_bar.progress(60)
            time.sleep(0.5)
            
            # 4단계: LLM 모델 초기화
            status_text.text("4/5: AI 모델 초기화 중...")
            llm = create_ollama_llm()
            progress_bar.progress(80)
            time.sleep(0.5)
            
            # 5단계: 분석 체인 생성
            status_text.text("5/5: 분석 체인 생성 중...")
            use_agentic = st.session_state.get('use_agentic', False)
            chain = create_analyst_chain(vectorstore, llm, use_agentic)
            progress_bar.progress(100)
            time.sleep(0.5)
            
            status_text.text("✅ 문서 처리 완료!")
            time.sleep(1)
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            return chain, len(chunks)
            
    except Exception as e:
        st.error(f"문서 처리 중 오류가 발생했습니다: {str(e)}")
        return None, 0

def main():
    # 메인 헤더
    st.markdown("""
    <div class="main-header">
        <h1>📊 나만의 경제분석 전문가팀</h1>
        <p>Word 문서를 업로드하고 경제 데이터에 대해 질문하세요!</p>
    </div>
    """, unsafe_allow_html=True)
    
    # 세션 상태 초기화
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "chain" not in st.session_state:
        st.session_state.chain = None
    if "doc_loaded" not in st.session_state:
        st.session_state.doc_loaded = False
    if "use_agentic" not in st.session_state:
        st.session_state.use_agentic = False
    
    # 사이드바 설정
    with st.sidebar:
        st.markdown("### ⚙️ 설정")
        
        # Ollama 연결 상태 확인
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.subheader("🔗 Ollama 서버 상태")
        connection_ok, connection_msg = check_ollama_connection()
        if connection_ok:
            st.markdown(f'<p class="status-success">✅ {connection_msg}</p>', unsafe_allow_html=True)
        else:
            st.markdown(f'<p class="status-error">❌ {connection_msg}</p>', unsafe_allow_html=True)
            st.info("Ollama 서버를 시작해주세요: `ollama serve`")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 모델 설치 상태 확인
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.subheader("🤖 모델 설치 상태")
        model_ok, model_msg = check_model_availability()
        if model_ok:
            st.markdown(f'<p class="status-success">✅ {model_msg}</p>', unsafe_allow_html=True)
        else:
            st.markdown(f'<p class="status-warning">⚠️ {model_msg}</p>', unsafe_allow_html=True)
            st.info("필요한 모델을 설치해주세요:")
            st.code("ollama pull exaone3.5:latest\nollama pull mxbai-embed-large:latest")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Agentic Workflow 설정
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.subheader("🧠 분석 모드")
        use_agentic = st.checkbox(
            "Agentic Workflow 사용",
            value=st.session_state.use_agentic,
            help="3명의 전문가(데이터 분석가, 경제학 교수, 금융 전략가)가 협력하여 답변합니다"
        )
        st.session_state.use_agentic = use_agentic
        
        if use_agentic:
            st.info("🤝 3명의 전문가 팀 모드")
        else:
            st.info("👤 단일 경제분석가 모드")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 파일 업로드
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.subheader("📄 문서 업로드")
        uploaded_file = st.file_uploader(
            "Word 문서 (.docx) 선택",
            type=['docx'],
            help="분석할 경제 데이터가 포함된 Word 문서를 업로드하세요"
        )
        
        if uploaded_file is not None:
            if st.button("📊 문서 분석 시작", type="primary"):
                if not connection_ok:
                    st.error("Ollama 서버에 연결할 수 없습니다.")
                elif not model_ok:
                    st.error("필요한 모델이 설치되지 않았습니다.")
                else:
                    # 문서 처리
                    chain, chunk_count = process_word_document_with_progress(uploaded_file)
                    
                    if chain is not None:
                        st.session_state.chain = chain
                        st.session_state.doc_loaded = True
                        st.session_state.messages = []  # 메시지 초기화
                        st.success(f"✅ 문서 처리 완료! ({chunk_count}개 청크 생성)")
                        st.rerun()
        
        if st.session_state.doc_loaded:
            if st.button("🔄 새 문서로 교체"):
                st.session_state.chain = None
                st.session_state.doc_loaded = False
                st.session_state.messages = []
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    
    # 메인 화면
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # 채팅 인터페이스
        st.subheader("💬 경제분석 전문가와 대화하기")
        
        if not st.session_state.doc_loaded:
            st.info("👈 사이드바에서 Word 문서를 업로드하여 분석을 시작하세요!")
            
            # 예시 질문들
            st.markdown("### 💡 질문 예시")
            example_questions = [
                "이 문서에서 가장 중요한 경제 지표는 무엇인가요?",
                "GDP 성장률의 추세를 분석해주세요.",
                "인플레이션 데이터를 바탕으로 한 투자 전략을 제안해주세요.",
                "금리 변동이 시장에 미치는 영향을 분석해주세요.",
                "주요 경제 위험 요소들을 식별해주세요.",
                "환율 변동이 수출입에 미치는 영향을 분석해주세요.",
                "부동산 시장의 전망을 분석해주세요.",
                "주식 시장의 투자 기회를 평가해주세요."
            ]
            
            for i, question in enumerate(example_questions, 1):
                st.markdown(f"{i}. {question}")
        else:
            # 채팅 메시지 표시
            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
            
            # 사용자 입력
            if prompt := st.chat_input("경제 데이터에 대해 질문하세요..."):
                # 사용자 메시지 추가
                st.session_state.messages.append({"role": "user", "content": prompt})
                with st.chat_message("user"):
                    st.markdown(prompt)
                
                # AI 응답 생성
                with st.chat_message("assistant"):
                    with st.spinner("분석 중..."):
                        try:
                            response = ask_analyst(st.session_state.chain, prompt)
                            st.markdown(response)
                            st.session_state.messages.append({"role": "assistant", "content": response})
                        except Exception as e:
                            error_msg = f"답변 생성 중 오류가 발생했습니다: {str(e)}"
                            st.error(error_msg)
                            st.session_state.messages.append({"role": "assistant", "content": error_msg})
    
    with col2:
        # 상태 정보
        st.subheader("📈 현재 상태")
        
        if st.session_state.doc_loaded:
            st.success("✅ 문서 로드됨")
            if st.session_state.use_agentic:
                st.info("🤝 3명 전문가 팀 모드")
            else:
                st.info("👤 단일 분석가 모드")
        else:
            st.warning("⚠️ 문서 미로드")
        
        # 대화 기록
        if st.session_state.messages:
            st.subheader("💭 대화 기록")
            st.write(f"총 {len(st.session_state.messages)}개 메시지")
            
            if st.button("🗑️ 대화 기록 삭제"):
                st.session_state.messages = []
                st.rerun()
        
        # 도움말
        st.subheader("💡 사용 팁")
        st.markdown("""
        - **문서 업로드**: 경제 보고서, 분석 자료, 정책 문서 등
        - **질문 유형**: 데이터 분석, 시장 전망, 투자 전략, 리스크 평가
        - **분석 모드**: 단일 분석가 또는 3명 전문가 팀 선택 가능
        """)
    
    # 푸터 도움말
    st.markdown("""
    <div class="footer">
        <h4>💡 질문 힌트</h4>
        <p><strong>경제 지표:</strong> GDP, 인플레이션, 실업률, 소비자물가지수, 생산자물가지수</p>
        <p><strong>시장 트렌드:</strong> 주가 지수, 환율 변동, 원자재 가격, 부동산 시장</p>
        <p><strong>투자 전략:</strong> 자산 배분, 리스크 관리, 포트폴리오 최적화, 시장 타이밍</p>
        <p><strong>정책 분석:</strong> 통화정책, 재정정책, 규제 환경, 국제 관계</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()