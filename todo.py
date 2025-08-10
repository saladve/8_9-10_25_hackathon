import streamlit as st
import datetime
import time
import ctypes
import uuid  # 修正：uuidライブラリをインポート

# # 画面ロック関数
# def lock_screen():
#      ctypes.windll.user32.LockWorkStation()

URL = 'https://kabekin.com/'

# 変換関数
def hms_to_seconds(hms_str):
    try:
        h, m, s = map(int, hms_str.split(":"))
        return h * 3600 + m * 60 + s
    except:
        return None
    
def seconds_to_hms(seconds):
    hrs, rem = divmod(int(seconds), 3600)
    mins, secs = divmod(rem, 60)
    return f"{hrs:02}:{mins:02}:{secs:02}"

# --------

# セッション初期化

if "start_time" not in st.session_state:
    st.session_state.start_time = None
if "time_limit" not in st.session_state:
    st.session_state.time_limit = 10  # 秒数
if "stopped" not in st.session_state:
    st.session_state.stopped = False

if "tasks" not in st.session_state:
    st.session_state.tasks = []
if "points" not in st.session_state:
    st.session_state.points = 0
if "background_set" not in st.session_state:
    st.session_state.background_set = False


# --- ブロック対象サイトリスト ---

NG_SITES = [
    "example.com",
    "twitter.com",
    "youtube.com"
]

# --------

# 報酬メッセージ：ポイント達成で、バナー形式で画面上部に表示
if st.session_state.points >= 50:
    with st.container():
        st.success(f"おめでとうございます！50ポイント達成！ **[報酬を開く]({URL})**", icon="🎉")


st.title("📝 ToDoリスト")

#  ポイント表示
st.markdown(f"### ポイント: **{st.session_state.points} pt**")
st.markdown("")

# 画面ロックボタン
if st.button("🔐 画面ロック", use_container_width=True):
    # 画面ロックの関数呼び出し（Windowsのみ対応のためコメントアウト）
    #lock_screen()
    None

# タスク追加フォーム
with st.form("task_form", clear_on_submit=True):
    st.subheader("タスクを追加")
    new_task = st.text_input("タスク名", value="")
    new_date = st.date_input("期限日", value=None)
    new_time_str = st.text_input("タイマー時間（HH:MM:SS）", value="00:00:10")
    new_priority = st.selectbox("重要度", [1, 2, 3, 4, 5], index=2)
    
    st.markdown("")
    submitted = st.form_submit_button("追加", use_container_width=True)
    if submitted and new_task.strip():
        task_details = {
            "id": str(uuid.uuid4()),
            "task": new_task.strip(),
            "date": new_date,
            "time": new_time_str,
            "running": False,
            "remaining": hms_to_seconds(new_time_str),
            "last_tick": None,
            "punished": False,
            "new_priority": new_priority,
            "simple": False,  # シンプルタスクのフラグ

        }
        if task_details["remaining"] is not None:
            st.session_state.tasks.append(task_details)
        else:
            st.error("入力されたタイマー時間の形式が正しくありません。（例: 00:30:00）")

# フォーム２：期限・時間なし
with st.form("task_form_without_date", clear_on_submit=True):
    st.subheader("シンプルタスク追加（日付・時間なし）")
    simple_task_name = st.text_input("タスク名（必須）", value="", key="simple_task")
    simple_priority = st.selectbox("重要度", [1, 2, 3, 4, 5], index=2, key="simple_priority")
    submitted_simple = st.form_submit_button("追加", use_container_width=True)
    if submitted_simple:
        if simple_task_name.strip() == "":
            st.error("タスク名は必須です。")
        else:
            st.session_state.tasks.append({
                "id": str(uuid.uuid4()),  
                "task": simple_task_name.strip(),
                "date": None,
                "time": "00:00:00",
                "running": False,
                "remaining": 0,
                "last_tick": None,
                "punished": False,
                "new_priority": simple_priority,
                "simple": True,  # シンプルタスクのフラグ
            })
            st.success(f"シンプルタスク「{simple_task_name}」を追加しました！")

st.markdown("**🚫 ブロック中のサイト一覧**")
for site in NG_SITES:
    st.write(f"- {site}")

# タスク表示
if st.session_state.tasks:
    st.subheader("📌 タスク一覧（重要度順）")

    # 重要度でソート
    st.session_state.tasks.sort(key=lambda x: x["new_priority"], reverse=True)

    for i, task in enumerate(st.session_state.tasks):

        with st.container(border=True):
            col1, col2 = st.columns([0.7, 0.3])
            
            if task["simple"] == True:
                with col1:
                    st.markdown(f"#### {task['task']}")
                    st.markdown(f"**重要度:** {task['new_priority']}")
            else:
                with col1:
                    st.markdown(f"#### {task['task']}")
                    st.markdown(f"**期限:** {task['date']}")
                    st.markdown(f"**残り作業時間:** {seconds_to_hms(task['remaining'])}")
                    st.markdown(f"**重要度:** {task['new_priority']}")
                
            if task["simple"] == True:
                with col2:
                    if st.button("完了", key=f"done_{i}", use_container_width=True):
                        st.session_state.points += 10
                        
                        st.session_state.tasks = [t for t in st.session_state.tasks if t["id"] != task["id"]]
                        st.rerun()
                    
                    if st.button("削除", key=f"delete_{task['id']}", use_container_width=True, type="primary"): # 修正：キーをIDに変更
                        st.session_state.tasks = [t for t in st.session_state.tasks if t["id"] != task["id"]]
                        st.rerun()
            else:
                with col2:
                    if task["remaining"] <= 0:
                        st.button("作業時間終了", disabled=True, use_container_width=True)
                        task["running"] = False
                    elif task["running"] == False:
                        if st.button("▶️ 開始", key=f"toggle_{task['id']}", use_container_width=True): # 修正：キーをIDに変更
                            # 修正：他のタスクの実行中フラグをリセット
                            for t in st.session_state.tasks:
                                t["running"] = False
                            task["running"] = True
                            task["last_tick"] = time.time()
                            st.rerun()
                    elif task["running"] == True:
                        if st.button("⏸️ 停止", key=f"stop_{task['id']}", use_container_width=True): # 修正：キーをIDに変更
                            task["running"] = False
                            task["last_tick"] = None
                            st.rerun()

                    
                    if st.button("完了", key=f"done_{i}", use_container_width=True):
                        if task["time"] == "00:00:00":
                            # タイマーなしタスク完了
                            st.session_state.points += 5
                        elif task["remaining"] > 0:
                            # 時間内に完了
                            st.session_state.points += 10
                        else:
                            # 時間超過
                            st.session_state.points -= 5
                        
                        st.session_state.tasks = [t for t in st.session_state.tasks if t["id"] != task["id"]]
                        st.rerun()
                    
                    if st.button("削除", key=f"delete_{task['id']}", use_container_width=True, type="primary"): # 修正：キーをIDに変更
                        st.session_state.tasks = [t for t in st.session_state.tasks if t["id"] != task["id"]]
                        st.rerun()

        # 罰動画再生
        if (task["remaining"] <= 0 and not task["punished"] and task["time"] != "00:00:00" and not task["simple"]):
            st.error("指定した作業時間内に終了しませんでした！ ポイントがマイナスになります")
            try:
                with open("abc.mp4", "rb") as f:
                    video_bytes = f.read()
                    st.video(video_bytes)
            except FileNotFoundError:
                st.error("abc.mp4 が見つかりません。スクリプトと同じフォルダに置いてください。") 

    # タイマー更新
    # 修正：実行中のタスクが1つだけになるようにロジックを整理
    running_tasks = [t for t in st.session_state.tasks if t["running"]]
    if running_tasks:
        running_task = running_tasks[0]
        now = time.time()
        elapsed = now - running_task["last_tick"]
        running_task["remaining"] = max(0, running_task["remaining"] - elapsed)
        running_task["last_tick"] = now
        time.sleep(1)
        st.rerun()
        
else: # タスクがない場合の処理
    st.info("タスクはまだありません。")