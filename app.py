# Streamlitライブラリをインポート（Webアプリケーション作成用）
import streamlit as st
# Google Gemini用のLangChainチャットモデルをインポート
from langchain_google_genai import ChatGoogleGenerativeAI
# LangChainのメッセージクラス（HumanMessage, AIMessage）をインポート
from langchain_core.messages import HumanMessage, AIMessage
# 環境変数を読み込むためのdotenvライブラリをインポート
from dotenv import load_dotenv
# OS関連の機能（環境変数アクセスなど）をインポート
import os

# 環境変数を読み込む
load_dotenv()

# ページ設定（タイトルとアイコンを設定）
st.set_page_config(page_title="Gemini Chat", page_icon="🤖")
# ページのメインタイトルを表示
st.title("Gemini Chat")

# APIキーの確認
# 環境変数またはStreamlit Cloudのsecretsから取得
api_key = os.getenv("GOOGLE_API_KEY") or st.secrets.get("GOOGLE_API_KEY")
# APIキーが設定されていない、またはデフォルト値の場合はエラーを表示
if not api_key or api_key == "your_api_key_here":
    # エラーメッセージを表示
    st.error("GOOGLE_API_KEYが設定されていません。.envファイルにAPIキーを設定してください。")
    # アプリケーションの実行を停止
    st.stop()

# Geminiモデルの初期化
# Streamlitのキャッシュ機能を使用してLLMインスタンスを再利用可能にする
@st.cache_resource
def get_llm():
    # ChatGoogleGenerativeAIインスタンスを作成して返す
    return ChatGoogleGenerativeAI(
        # 使用するGeminiモデル名を指定
        model="gemini-2.0-flash",
        # Google APIキーを渡す
        google_api_key=api_key
    )

# LLMインスタンスを取得（キャッシュから取得されるか、新規作成される）
llm = get_llm()

# 会話履歴の初期化
# セッション状態にmessagesキーが存在しない場合（初回アクセス時）
if "messages" not in st.session_state:
    # 空のリストで会話履歴を初期化
    st.session_state.messages = []

# 会話履歴の表示
# 保存されているすべてのメッセージをループ処理
for message in st.session_state.messages:
    # メッセージの役割（user/assistant）に応じたチャットメッセージコンテナを作成
    with st.chat_message(message["role"]):
        # メッセージの内容をMarkdown形式で表示
        st.markdown(message["content"])

# ユーザー入力
# チャット入力フィールドからユーザーの入力を取得（入力がある場合のみ処理）
if prompt := st.chat_input("メッセージを入力してください"):
    # ユーザーメッセージを表示・保存
    # セッション状態の会話履歴にユーザーメッセージを追加
    st.session_state.messages.append({"role": "user", "content": prompt})
    # ユーザーメッセージ用のチャットコンテナを作成
    with st.chat_message("user"):
        # ユーザーの入力内容をMarkdown形式で表示
        st.markdown(prompt)

    # LangChain用のメッセージ履歴を作成
    # LangChainで使用するメッセージリストを初期化
    langchain_messages = []
    # セッション状態のすべてのメッセージをループ処理
    for msg in st.session_state.messages:
        # メッセージがユーザーからのものの場合
        if msg["role"] == "user":
            # HumanMessageオブジェクトを作成してリストに追加
            langchain_messages.append(HumanMessage(content=msg["content"]))
        # メッセージがAIからのものの場合
        else:
            # AIMessageオブジェクトを作成してリストに追加
            langchain_messages.append(AIMessage(content=msg["content"]))

    # AIの応答を生成
    # アシスタントメッセージ用のチャットコンテナを作成
    with st.chat_message("assistant"):
        # ローディングスピナーを表示
        with st.spinner("考え中..."):
            # LLMにメッセージ履歴を渡して応答を生成
            response = llm.invoke(langchain_messages)
            # AIの応答内容をMarkdown形式で表示
            st.markdown(response.content)

    # AIの応答を保存
    # セッション状態の会話履歴にAIの応答を追加
    st.session_state.messages.append({"role": "assistant", "content": response.content})
