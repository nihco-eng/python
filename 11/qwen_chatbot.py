import gradio as gr
import ollama
import os

# 사용할 Ollama 모델 이름
OLLAMA_MODEL = "qwen3:1.7b"
SYSTEM_PROMPT = "You are a helpful and friendly assistant named Qwen-Bot. Please respond concisely and clearly, maintaining the context of the conversation."

def ollama_chat_stream(message, history):
    """
    사용자의 메시지와 채팅 기록(history)을 받아 Ollama 모델의 응답을 스트리밍합니다.
    Gradio의 history는 Ollama API에 필요한 메시지 형식으로 자동 변환됩니다.
    """
    
    # Gradio history 형식을 Ollama chat API의 messages 형식으로 변환합니다.
    # history는 list of dicts: [{"role": "user", "content": "질문"}, {"role": "assistant", "content": "답변"}, ...]
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]
    
    # 이전 대화 기록 추가 (멀티턴 대화 구현)
    # history는 이미 Gradio에 의해 올바른 role/content 형식으로 전달됩니다.
    for item in history:
        messages.append(item)
    
    # 현재 사용자 메시지 추가
    messages.append({"role": "user", "content": message})
    
    print(f"DEBUG: Messages sent to Ollama: {messages}") # 디버깅용
    
    # Ollama chat API 호출 (스트리밍 활성화)
    try:
        response_stream = ollama.chat(
            model=OLLAMA_MODEL,
            messages=messages,
            stream=True
        )
        
        # 스트리밍 응답을 Gradio에 yield하여 실시간 업데이트를 구현합니다.
        full_response = ""
        for chunk in response_stream:
            # 응답 본문 추출 및 누적
            if chunk.get("done") is False and chunk.get("message") is not None:
                content = chunk["message"]["content"]
                full_response += content
                yield full_response
                
    except ollama.RequestError as e:
        yield f"ERROR: Ollama 요청 중 오류 발생. 서버가 실행 중이거나 모델({OLLAMA_MODEL})이 다운로드되었는지 확인하세요. 오류 메시지: {e}"
    except Exception as e:
        yield f"ERROR: 예기치 않은 오류 발생: {e}"


# Gradio ChatInterface 설정
demo = gr.ChatInterface(
    fn=ollama_chat_stream,
    type="messages",
    theme="soft",
    title=f"Qwen-Bot: Ollama ({OLLAMA_MODEL}) Gradio Chatbot",
    description="Ollama로 구동되는 LLM 챗봇입니다. 채팅 기록이 유지되어 멀티턴 대화가 가능합니다."
)

# Gradio 애플리케이션 실행
if __name__ == "__main__":
    print(f"Gradio 애플리케이션을 시작합니다. 모델: {OLLAMA_MODEL}")
    print("---------------------------------------------------------")
    print("!! 중요: 이 코드를 실행하기 전에 Ollama 서버가 켜져 있어야 합니다 !!")
    print("---------------------------------------------------------")
    
    # 윈도우 환경에서는 일반적으로 'localhost'로 충분하며, inbrowser=True로 자동 실행합니다.
    demo.launch(inbrowser=True)