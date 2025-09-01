# economic_analyst.py
# 나만의 경제분석 전문가팀 구현 코드 - Ollama 로컬 모델 사용 버전

import os
import tempfile
import logging
from typing import List, Optional, Tuple
from langchain_community.document_loaders import Docx2txtLoader # type: ignore
from langchain_text_splitters import RecursiveCharacterTextSplitter # type: ignore
from langchain_community.vectorstores import FAISS # type: ignore
from langchain.chains.combine_documents import create_stuff_documents_chain # type: ignore
from langchain.chains import create_retrieval_chain # type: ignore
from langchain_core.prompts import ChatPromptTemplate # type: ignore
from langchain_community.llms import Ollama # type: ignore
from langchain_community.embeddings import OllamaEmbeddings # type: ignore
from langchain_core.documents import Document # type: ignore

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ------------------ 기본 설정 ------------------
# 로컬 Ollama 설정
OLLAMA_BASE_URL = "http://localhost:11434"  # Ollama의 기본 URL
MODEL_NAME = "exaone3.5:latest"  # 사용할 모델
EMBEDDING_MODEL = "mxbai-embed-large:latest"  # 임베딩에 사용할 모델

# 문서 처리 설정
CHUNK_SIZE = 800  # 청크 크기 (글자 수) - 경제 문서에 최적화
CHUNK_OVERLAP = 150  # 청크 간 겹치는 부분 (글자 수)
SEARCH_K = 4  # 검색할 관련 문서 수

# ------------------ 함수 정의 ------------------
def load_word(word_file) -> List[Document]:
    """
    업로드된 Word 파일을 로드하는 함수
    
    Args:
        word_file: 업로드된 Word 파일 객체
    
    Returns:
        로드된 Word 문서 객체 리스트
    
    Raises:
        ValueError: 파일이 비어있거나 손상된 경우
        Exception: 파일 로드 중 오류 발생 시
    """
    try:
        # 파일 크기 확인
        file_content = word_file.getvalue()
        if len(file_content) == 0:
            raise ValueError("업로드된 파일이 비어있습니다.")
        
        # 임시 파일로 저장
        with tempfile.NamedTemporaryFile(delete=False, suffix='.docx') as tmp_file:
            tmp_file.write(file_content)
            tmp_path = tmp_file.name
        
        # Word 로더 사용하여 문서 로드
        loader = Docx2txtLoader(tmp_path)
        documents = loader.load()
        
        # 임시 파일 삭제
        os.unlink(tmp_path)
        
        # 문서 내용 검증
        if not documents:
            raise ValueError("문서에서 텍스트를 추출할 수 없습니다.")
        
        # 빈 문서 필터링
        documents = [doc for doc in documents if doc.page_content.strip()]
        
        if not documents:
            raise ValueError("문서에 유효한 텍스트 내용이 없습니다.")
        
        logger.info(f"Word 문서 로드 완료: {len(documents)}개 문서")
        return documents
        
    except Exception as e:
        logger.error(f"Word 파일 로드 중 오류: {str(e)}")
        raise Exception(f"Word 파일 로드 실패: {str(e)}")

def split_documents(documents: List[Document]) -> List[Document]:
    """
    문서를 작은 청크로 분할하는 함수
    
    Args:
        documents: 문서 객체 리스트
    
    Returns:
        분할된 청크 리스트
    
    Raises:
        Exception: 문서 분할 중 오류 발생 시
    """
    try:
        # 재귀적 문자 분할기 생성 (경제 문서에 최적화된 설정)
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            separators=["\n\n", "\n", ". ", " ", ""],  # 경제 문서에 적합한 분할 기준
            length_function=len
        )
        
        # 문서 분할 실행
        chunks = text_splitter.split_documents(documents)
        
        # 청크 품질 검증
        valid_chunks = []
        for chunk in chunks:
            content = chunk.page_content.strip()
            if len(content) > 50:  # 너무 짧은 청크 제외
                valid_chunks.append(chunk)
        
        if not valid_chunks:
            raise Exception("유효한 문서 청크를 생성할 수 없습니다.")
        
        logger.info(f"문서 분할 완료: {len(valid_chunks)}개 청크")
        return valid_chunks
        
    except Exception as e:
        logger.error(f"문서 분할 중 오류: {str(e)}")
        raise Exception(f"문서 분할 실패: {str(e)}")

def create_vectorstore(chunks: List[Document]):
    """
    문서 청크를 벡터화하여 저장소를 생성하는 함수
    
    Args:
        chunks: 문서 청크 리스트
    
    Returns:
        생성된 벡터 저장소
    
    Raises:
        Exception: 벡터 저장소 생성 중 오류 발생 시
    """
    try:
        # Ollama 임베딩 모델 사용
        embeddings = OllamaEmbeddings(
            base_url=OLLAMA_BASE_URL,
            model=EMBEDDING_MODEL
        )
        
        # FAISS 벡터 저장소 생성
        vectorstore = FAISS.from_documents(chunks, embeddings)
        
        logger.info(f"벡터 저장소 생성 완료: {len(chunks)}개 청크")
        return vectorstore
        
    except Exception as e:
        logger.error(f"벡터 저장소 생성 중 오류: {str(e)}")
        raise Exception(f"벡터 저장소 생성 실패: {str(e)}")

def create_ollama_llm():
    """
    Ollama LLM 모델을 생성하는 함수
    
    Returns:
        Ollama LLM 모델 객체
    
    Raises:
        Exception: 모델 초기화 중 오류 발생 시
    """
    try:
        # Ollama 모델 초기화
        llm = Ollama(
            base_url=OLLAMA_BASE_URL,
            model=MODEL_NAME,
            temperature=0.1,  # 경제 분석에 더 적합한 낮은 temperature
            timeout=120  # 타임아웃 설정
        )
        
        logger.info("Ollama LLM 모델 초기화 완료")
        return llm
        
    except Exception as e:
        logger.error(f"Ollama LLM 모델 초기화 중 오류: {str(e)}")
        raise Exception(f"LLM 모델 초기화 실패: {str(e)}")

def create_analyst_chain(vectorstore, llm, use_agentic: bool = False):
    """
    경제분석 전문가 RAG 체인을 생성하는 함수
    
    Args:
        vectorstore: 벡터 저장소
        llm: Ollama 언어 모델 객체
        use_agentic: Agentic Workflow 사용 여부
    
    Returns:
        생성된 RAG 체인
    
    Raises:
        Exception: 체인 생성 중 오류 발생 시
    """
    try:
        # 검색기 생성 (경제 분석에 최적화된 설정)
        retriever = vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={
                "k": SEARCH_K,
                "score_threshold": 0.7  # 관련성 임계값
            }
        )
        
        # 프롬프트 템플릿 선택
        if use_agentic:
            # Agentic Workflow 프롬프트 (개선된 버전)
            prompt = ChatPromptTemplate.from_template("""
당신은 경제분석 전문가팀으로, 다음 3명의 전문가가 협력하여 질문자의 질문에 답변합니다:

## 전문가 팀 구성

**1. [데이터 분석가 Min]** - 경제 데이터와 통계 전문가
- 문서의 경제 데이터를 정확하게 인용하고 수치를 분석합니다
- 트렌드, 패턴, 이상치를 식별하고 시각적 설명을 제공합니다
- 데이터의 신뢰성과 한계를 평가합니다

**2. [경제학 교수 Park]** - 경제 이론과 정책 전문가
- 관련 경제 이론과 개념을 명확하게 설명합니다
- 경제 데이터의 의미와 시사점을 깊이 있게 분석합니다
- 정책적 관점에서 현상을 해석합니다

**3. [금융 전략가 Lee]** - 투자 전략과 리스크 관리 전문가
- 데이터 기반 투자 전략과 실행 방안을 제안합니다
- 시장 전망과 잠재적 리스크를 평가합니다
- 포트폴리오 최적화 방안을 제시합니다

## 분석 요청
**문서 내용:**
{context}

**질문:**
{question}

## 응답 형식
1. **Min의 데이터 분석**: 관련 경제 데이터와 통계 요약
2. **Park의 이론적 해석**: 경제 이론과 정책적 시사점
3. **Lee의 전략적 제안**: 투자 전략과 리스크 관리 방안
4. **팀 종합 분석**: 최종 분석과 실행 가능한 제안

각 전문가의 역할을 명확히 구분하여 답변하되, 자연스러운 대화 흐름을 유지하세요.
문서에 없는 내용에 대해서는 솔직히 모른다고 말해주세요.
""")
        else:
            # 기본 경제분석가 프롬프트 (개선된 버전)
            prompt = ChatPromptTemplate.from_template("""
당신은 경제분석 전문가입니다. 경제 데이터와 시장 동향에 대한 깊이 있는 분석을 제공합니다.

## 분석 원칙
- 문서의 내용을 기반으로 정확하고 객관적인 분석을 제공합니다
- 경제 이론과 실제 데이터를 연결하여 설명합니다
- 투자자와 정책 입안자에게 실용적인 인사이트를 제공합니다
- 불확실성과 리스크를 명확히 언급합니다

## 분석 요청
**문서 내용:**
{context}

**질문:**
{question}

## 답변 구조
1. **핵심 데이터 요약**: 질문과 관련된 주요 경제 지표와 수치
2. **이론적 분석**: 관련 경제 이론과 데이터 해석
3. **시장 시사점**: 투자 및 정책적 관점에서의 분석
4. **실행 방안**: 구체적인 투자 전략이나 대응 방안
5. **리스크 고려사항**: 주의해야 할 위험 요소와 불확실성

문서에 없는 내용에 대해서는 솔직히 모른다고 말하고, 가능한 한 구체적인 수치와 근거를 제시하세요.
""")
        
        # 문서 체인 생성
        document_chain = create_stuff_documents_chain(
            llm=llm,
            prompt=prompt,
            document_variable_name="context"
        )
        
        # 검색 체인 생성
        retrieval_chain = create_retrieval_chain(
            retriever=retriever,
            combine_docs_chain=document_chain
        )
        
        logger.info(f"RAG 체인 생성 완료 (Agentic: {use_agentic})")
        return retrieval_chain
        
    except Exception as e:
        logger.error(f"RAG 체인 생성 중 오류: {str(e)}")
        raise Exception(f"RAG 체인 생성 실패: {str(e)}")

def ask_analyst(chain, question: str) -> str:
    """
    경제분석 전문가팀에게 질문하고 답변을 받는 함수
    
    Args:
        chain: RAG 체인
        question: 질문 문자열
    
    Returns:
        답변 문자열
    
    Raises:
        Exception: 답변 생성 중 오류 발생 시
    """
    try:
        if not question.strip():
            raise ValueError("질문이 비어있습니다.")
        
        # 체인 실행하여 응답 얻기
        response = chain.invoke({"input": question, "question": question})
        
        if "answer" not in response:
            raise Exception("응답에서 답변을 찾을 수 없습니다.")
        
        answer = response["answer"]
        
        if not answer.strip():
            raise Exception("생성된 답변이 비어있습니다.")
        
        logger.info(f"질문 처리 완료: {len(question)}자 질문 -> {len(answer)}자 답변")
        return answer
        
    except Exception as e:
        logger.error(f"답변 생성 중 오류: {str(e)}")
        raise Exception(f"답변 생성 실패: {str(e)}")

def process_word_document(word_file) -> Tuple[Optional[object], int]:
    """
    Word 문서를 전체 처리하는 통합 함수
    
    Args:
        word_file: 업로드된 Word 파일 객체
    
    Returns:
        (chain, chunk_count): 생성된 체인과 청크 수
        실패 시 (None, 0)
    """
    try:
        # 1단계: Word 파일 로드
        documents = load_word(word_file)
        
        # 2단계: 문서 분할
        chunks = split_documents(documents)
        
        # 3단계: 벡터 저장소 생성
        vectorstore = create_vectorstore(chunks)
        
        # 4단계: LLM 모델 초기화
        llm = create_ollama_llm()
        
        # 5단계: 분석 체인 생성 (기본값: 단일 분석가 모드)
        chain = create_analyst_chain(vectorstore, llm, use_agentic=False)
        
        return chain, len(chunks)
        
    except Exception as e:
        logger.error(f"문서 처리 중 오류: {str(e)}")
        return None, 0