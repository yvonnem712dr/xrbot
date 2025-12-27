from flask import Flask, request, abort
from linebot.v3 import (
    WebhookHandler
)
from linebot.v3.exceptions import (
    InvalidSignatureError
)
from linebot.v3.messaging import (
    Configuration,
    ApiClient,
    MessagingApi,
    ReplyMessageRequest,
    TextMessage,
    VideoMessage,
    AudioMessage,
    ImageMessage,
    LocationMessage,
    TemplateMessage,
    ConfirmTemplate,
    ButtonsTemplate,
    MessageAction,
    URIAction,
    PostbackAction,
)
from linebot.v3.webhooks import (
    MessageEvent,
    PostbackEvent,
    ImageMessageContent,
    TextMessageContent
)
import os

app = Flask(__name__)

configuration = Configuration(access_token=os.getenv('CHANNEL_ACCESS_TOKEN'))
line_handler = WebhookHandler(os.getenv('CHANNEL_SECRET'))

user_state = {}

@app.route("/callback", methods=['POST'])
def callback():
    # get X-Line-Signature header value
    signature = request.headers['X-Line-Signature']

    # get request body as text
    body = request.get_data(as_text=True)
    app.logger.info("Request body: " + body)

    # handle webhook body
    try:
        line_handler.handle(body, signature)
    except InvalidSignatureError:
        app.logger.info("Invalid signature. Please check your channel access token/channel secret.")
        abort(400)

    return 'OK'


@line_handler.add(MessageEvent)
def handle_message(event):
    user_id = event.source.user_id
    message = event.message

    if user_id not in user_state:
        user_state[user_id] = {
            "main_step": "intro",
            "sub_step": "waiting_ready"
        }

    state = user_state[user_id]
    user_text = None
    user_pic = None

    if isinstance(message, TextMessageContent):
        user_text = event.message.text
    elif isinstance(message, ImageMessageContent):
        user_pic = event.message.id

    print("current state:", state)
    print("user_text:", user_text)
    print("user_pic", user_pic)

    with ApiClient(configuration) as api_client:
        line_bot_api = MessagingApi(api_client)
    

        #起點開始
        if state["main_step"] == "intro":
            if state["sub_step"] == "waiting_ready":
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[
                            TemplateMessage(
                                alt_text="是否準備好開始夜訪興仁公園？",
                                template=ButtonsTemplate(
                                    title="準備好出發了嗎？🌙",
                                    text='若一切都準備好了，請點下方按鈕開始旅程。',
                                    actions=[
                                        MessageAction(label='我準備好了', text='準備好了')
                                    ]
                                )
                            )
                        ]
                    )
                )
                state["sub_step"] = "waiting_readyconfirm"

            elif state["sub_step"] == "waiting_readyconfirm" and user_text == "準備好了":
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[
                            TextMessage(text='今晚，我把白日的喧囂藏在水底。'),
                            TextMessage(text='我們暫時不要打開提燈，請先在起點停留1分鐘：\n\n想想看，夜裡的公園，給你什麼感覺？\n\n是安靜、神祕，還是微微興奮？'),
                            TemplateMessage(
                                alt_text="請告訴我你的感受。",
                                template=ButtonsTemplate(
                                    title="請告訴我你的感受",
                                    text='從以下選一個最接近的感覺～',
                                    actions=[
                                        MessageAction(label='安靜', text='安靜'),
                                        MessageAction(label='神秘', text='神秘'),
                                        MessageAction(label='興奮', text='興奮'),
                                        MessageAction(label='其他', text='其他')
                                    ]
                                )
                            )
                        ]
                    )
                )
                state["sub_step"] = "waiting_feeling"
        
            elif state["sub_step"] == "waiting_feeling":
                if user_text in ['安靜', '神秘', '興奮']:
                    user_state[user_id]["feeling"] = user_text
                    line_bot_api.reply_message_with_http_info(
                        ReplyMessageRequest(
                            reply_token=event.reply_token,
                            messages=[
                                TextMessage(text='收到了！\n\n接下來，請根據地圖去一個可以坐下的地方——那裡有屋簷、有樹影，有人在白天泡茶聊天的亭子。\n\n到那裡，我們要用光寫下今晚的第一個符號。'),
                                TextMessage(text='抵達後，請在選單中點選：\n\n『點1』，讓我知道你到了。')
                            ]
                        )
                    )
                    state["main_step"] = "p1"
                    state["sub_step"] = "waiting_arrival"

                elif user_text == '其他':
                    line_bot_api.reply_message_with_http_info(
                        ReplyMessageRequest(
                            reply_token=event.reply_token,
                            messages=[TextMessage(text="那你覺得是什麼樣的感覺呢？請輸入訊息告訴我~")]
                        )
                    )       
                    state["sub_step"] = "waiting_other_feeling"
            
            elif state["sub_step"] == "waiting_other_feeling" and user_text:
                user_state[user_id]["feeling"] = user_text
                line_bot_api.reply_message_with_http_info(
                        ReplyMessageRequest(
                            reply_token=event.reply_token,
                            messages=[
                                TextMessage(text='收到了！\n\n接下來，請根據地圖去一個可以坐下的地方——那裡有屋簷、有樹影，有人在白天泡茶聊天的亭子。\n\n到那裡，我們要用光照出今晚的第一個光影。'),
                                TextMessage(text='▶️抵達後，請在選單中點選：\n\n『點1』，讓我知道你到了。')
                            ]
                        )
                    )
                state["main_step"] = "p1"
                state["sub_step"] = "waiting_arrival"

       
        #到點一
        elif state["main_step"] == "p1":
            if state["sub_step"] == "waiting_arrival" and user_text == "我到點1了":
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[
                            TextMessage(text="每位玩家手上的手電筒，光的顏色都不太一樣——紅、藍、綠……像是夜裡藏著的小心思。"),
                            TextMessage(text="🔵請大家同時打開燈，把光照向泡茶亭屋頂...\n看看當這些顏色碰在一起，會呈現怎樣的樣貌呢?"),
                            TemplateMessage(
                                alt_text="光呈現了什麼樣的樣貌呢？",
                                template=ButtonsTemplate(
                                    title="光呈現了什麼樣的樣貌呢？",
                                    text='請選擇',
                                    actions=[
                                        MessageAction(label='夕陽', text='夕陽'),
                                        MessageAction(label='霧氣', text='霧氣'),
                                        MessageAction(label='波紋', text='波紋'),
                                        MessageAction(label='其他', text='其他')
                                    ]
                                )
                            )
                        ]
                    )
                )
                state["sub_step"] = "waiting_drawing_desc"

            elif state["sub_step"] == "waiting_drawing_desc":
                if user_text in ['夕陽', '霧氣', '波紋']:
                    user_state[user_id]["drawing_desc"] = user_text
                    user_state[user_id]["drawing_desc"] = user_text
                    url = request.url_root + 'static/realmusic.mp3'
                    url = url.replace("http", "https")
                    app.logger.info("url-" + url)
                    duration = 103
                    000
                    line_bot_api.reply_message_with_http_info(
                        ReplyMessageRequest(
                            reply_token=event.reply_token,
                            messages=[
                                TextMessage(text='原來如此。\n\n光的重疊，或許這是夜裡的「對話」——\n當我們的光匯聚，世界不再只有單一顏色。'),
                                TextMessage(text='🔵現在，請提著燈、參考手中的地圖，往有遊具的方向走去:\n那裡有更多奇怪的影子，等著和你一起變形。'),
                                TextMessage(text='而夜裡的路，不該只是被走過\n請播放這段音樂，當旋律加快，就讓你的步伐也跟著輕快；當旋律放慢，便放緩腳步\n\n不需要急著抵達，只要讓自己，成為音樂的一部分。'),
                                AudioMessage(original_content_url=url, duration = duration),
                                TextMessage(text='▶️抵達後，請在選單中點選：\n『點2』，讓我知道你到了。')
                            ]
                        )
                    )
                    state["main_step"] = "p2"
                    state["sub_step"] = "waiting_arrival"

                elif user_text == '其他':
                    line_bot_api.reply_message_with_http_info(
                        ReplyMessageRequest(
                            reply_token=event.reply_token,
                            messages=[TextMessage(text="你的光呈現出什麼呢？請輸入訊息告訴我")]
                        )
                    )       
                    state["sub_step"] = "waiting_other_drawdesc"
            
            elif state["sub_step"] == "waiting_other_drawdesc" and user_text:
                user_state[user_id]["drawing_desc"] = user_text
                url = request.url_root + 'static/realmusic.mp3'
                url = url.replace("http", "https")
                app.logger.info("url-" + url)
                duration = 103000
                line_bot_api.reply_message_with_http_info(
                        ReplyMessageRequest(
                            reply_token=event.reply_token,
                            messages=[
                                TextMessage(text='非常有趣的形狀。\n夜裡的風，會記下你剛剛畫下的光痕，也許某個時刻，風會再把它送回給你。'),
                                TextMessage(text='🔵現在，請提著燈、參考手中的地圖，往有遊具的方向走去:\n那裡有更多奇怪的影子，等著和你一起變形。'),
                                TextMessage(text='而夜裡的路，不該只是被走過\n請播放這段音樂，當旋律加快，就讓你的步伐也跟著輕快；當旋律放慢，便放緩腳步\n\n不需要急著抵達，只要讓自己，成為音樂的一部分。'),
                                AudioMessage(original_content_url=url, duration = duration),
                                TextMessage(text='▶️抵達後，請在選單中點選：\n『點2』，讓我知道你到了。')
                            ]
                        )
                    )
                state["main_step"] = "p2"
                state["sub_step"] = "waiting_arrival"

        #到點2
        elif state["main_step"] == "p2":
            if state["sub_step"] == "waiting_arrival" and user_text == "我到點2了":
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[
                            TextMessage(text="挑一件遊樂器材，用手電筒照著它、細細觀察它投下的影子。"),
                            TextMessage(text="🔦尋找出奇異的生物。也許這才是器材真實的樣子。"),
                            TextMessage(text="📸完成後，請先拍張照回傳讓我看看！")
                        ]
                    )   
                )
                state["sub_step"] = "waiting_monsterpic"

            elif state["sub_step"] == "waiting_monsterpic":
                if user_pic:
                    user_state[user_id]["monsterpic"] = user_pic
                if user_text:
                    user_state[user_id]["monstername"] = user_text

                if "monsterpic" in user_state[user_id] and "monstername" in user_state[user_id]:
                    line_bot_api.reply_message_with_http_info(
                            ReplyMessageRequest(
                            reply_token=event.reply_token,
                            messages=[
                                TextMessage(text=f"夜裡的風會帶著這隻「{user_text}」遊走整座公園，也許牠會守護你，直到天亮。"),
                                TextMessage(text="接下來，請根據地圖走到點3，你會看到幾條分岔的路口。光會告訴你，該往哪裡去。"),
                                TextMessage(text='▶️抵達後，請在選單中點選：\n『點3』，讓我知道你到了。')
                            ]
                        )
                    )
                    state["main_step"] = "p3"
                    state["sub_step"] = "waiting_arrival"

                else:
                    reminder = "請再傳一張照片喔" if "monsterpic" not in user_state[user_id] else "🔵請用三個字以內為他取名。\n(例：長頸魚、巨象鼻)\n\n他叫什麼名字呢？"
                    line_bot_api.reply_message_with_http_info(
                        ReplyMessageRequest(
                            reply_token=event.reply_token,
                            messages=[TextMessage(text=reminder)]
                        )
                    )

        #到點3
        elif state["main_step"] == "p3":
            if state["sub_step"] == "waiting_arrival" and user_text == "我到點3了":
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[
                            TextMessage(text="這裡有幾條分岔路：\n\n🔵請把手電筒放在地上，將手電筒輕輕旋轉，讓光束停留的方向，成為你今晚前行的路。"),
                            TextMessage(text="沿著光指引的方向，走到明顯變黑的地方..."),
                            TemplateMessage(
                                alt_text="完成並抵達後請點選「完成」",
                                template=ButtonsTemplate(
                                    title="完成並抵達後請點選「完成」",
                                    text='請點選完成⬇️',
                                    actions=[
                                        MessageAction(label='完成', text='完成')
                                    ]
                                )
                            )
                        ]
                    )
                )
                
                state["main_step"] = "p3"
                state["sub_step"] = "waiting_action_done"

            elif state["sub_step"] == "waiting_action_done" and user_text == "完成":
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[
                            TextMessage(text="現在，請停下來，先關掉手電筒，感覺一下，在黑暗中你能看清多少？\n再打開手電筒，仔細看看你周圍。"),
                            TextMessage(text="高低起伏的地面、難以察覺的坑洞、被私人物品裝飾的樹、藉由手中的光與周遭物件形成的影子...\n\n🔵請回覆我：打開燈之後，你看見了什麼原本沒注意到的事物？")
                        ]
                    )
                )
                state["sub_step"] = "waiting_discover"

            elif state["sub_step"] == "waiting_discover" and user_text:
                user_state[user_id]["discover"] = user_text
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[
                            TextMessage(text="謝謝你帶來的發現！\n📸也請拍張照片給我們，紀錄下你的發現吧")
                        ]
                    )
                )
                state["sub_step"] = "waiting_discover_pic"

            elif state["sub_step"] == "waiting_discover_pic" and user_pic:
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[
                            TextMessage(text="有些物件在光下輪廓才會出來，你為這裡留下了一束光。\n\n接著請根據地圖去到點4，那邊有一座橋正等待你的探索。"),
                            TextMessage(text='▶️抵達後，請在選單中點選：\n『點4』，讓我知道你到了。')
                        ]
                    )
                )
                state["main_step"] = "p4"
                state["sub_step"] = "waiting_arrival"
                

        #到點4
        elif state["main_step"] == "p4":
            if state["sub_step"] == "waiting_arrival" and user_text == "我到點4了":
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[
                            TextMessage(text="你踏上橋面，夜色與光交織，整座橋化作一條緩緩流動的銀河。"),
                            TextMessage(text="🔵請先用文字回覆：你是什麼星座呢？"),
                        ]
                    )
                )
                state["sub_step"] = "waiting_sign"

            elif state["sub_step"] == "waiting_sign" and user_text:
                user_state[user_id]["sign"] = user_text
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[
                            TextMessage(text="🔵接著，在星河的橋之中，請尋找那顆屬於你的星座\n📸將它拍下來，留作今晚旅程的印記。"),       
                        ]
                    )
                )
                state["sub_step"] = "waiting_signpic"
            
            elif state["sub_step"] == "waiting_signpic" and user_pic:
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[
                            TextMessage(text="恭喜你找到了你的星座。今晚的光，都在記錄你們的身影。"),
                            TextMessage(text="接下來請前往點五，過程中會是段有點距離的漂流，正如夜間的河水也用同樣的速度移動著。\n\n但別忘記保持探索夜間公園的心💙，一邊漂流、一邊感受"),
                            TextMessage(text="▶️抵達後，請在選單中點選：\n『點5』，讓我知道你到了。")
                        ]
                    )
                )
                state["main_step"] = "p5"
                state["sub_step"] = "waiting_arrival"
        #點5   
        elif state["main_step"] == "p5":
            if state["sub_step"] == "waiting_arrival" and user_text == "我到點5了":
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[
                            TextMessage(text="🏃‍♂️ 挑一項設施，先用燈光照著它，再上去動一動，感受光陪伴你的身體。"),
                            TextMessage(text="完成後，請回我："),
                            TemplateMessage(
                                alt_text="被喚醒的是哪個部位呢？",
                                template=ButtonsTemplate(
                                    title="被喚醒的是哪個部位呢？",
                                    text='請選擇⬇️',
                                    actions=[
                                        MessageAction(label='肩頸', text='肩頸'),
                                        MessageAction(label='手臂', text='手臂'),
                                        MessageAction(label='腰', text='腰'),
                                        MessageAction(label='腿部', text='腿部')
                                    ]
                                )
                            )
                        ]
                    )
                )
                state["sub_step"] = "waiting_pe"

            elif state["sub_step"] == "waiting_pe" and user_text:
                user_state[user_id]["pe"] = user_text
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[
                            TextMessage(text="非常好，光與身體的對話正悄然進行。\n\n而這裡還有一個不是市府設置、不可移動的「民間設施」🤫慢慢逛一圈，用光去找它。\n\n📷💬找到後，拍照並用文字描述它的樣子與功能。"),
                            TemplateMessage(
                                alt_text="若需提示，可點選提示按鈕",
                                template=ButtonsTemplate(
                                    title="若需提示，可點選提示按鈕",
                                    text="⬇提示按鈕",
                                    actions=[
                                        MessageAction(label="我需要提示", text="提示")
                                    ]
                                )
                            )
                        ]
                    )
                )
                state["sub_step"] = "waiting_found_pic"

            elif state["sub_step"] == "waiting_found_pic" and user_text in["提示","更多提示"]:
                if user_text == "提示":
                    line_bot_api.reply_message_with_http_info(
                        ReplyMessageRequest(
                            reply_token=event.reply_token,
                            messages=[
                                TextMessage(text="夜河悄悄提醒：別急著找熱鬧的地方，真正特別的東西，通常會靜靜地待在一旁。"),
                                TemplateMessage(
                                    alt_text="若需更多提示，可點選提示按鈕",
                                    template=ButtonsTemplate(
                                        title="若需更多提示，可點選提示按鈕",
                                        text="⬇提示按鈕",
                                        actions=[
                                            MessageAction(label="我需要更多提示", text="更多提示")
                                        ]
                                    )
                                )
                            ]
                        )
                    )           

                elif user_text == "更多提示":
                    line_bot_api.reply_message_with_http_info(
                        ReplyMessageRequest(
                            reply_token=event.reply_token,
                            messages=[
                                TextMessage(text="留意那些大樹邊緣的石頭，或許你能找到。")
                            ]
                        )
                    )

            elif state["sub_step"] == "waiting_found_pic":
                if user_pic:
                    user_state[user_id]["found_pic"] = user_pic
                if user_text and user_text not in ["提示", "更多提示"]:
                    user_state[user_id]["found_desc"] = user_text

                if "found_pic" in user_state[user_id] and "found_desc" in user_state[user_id]:
                    line_bot_api.reply_message_with_http_info(
                        ReplyMessageRequest(
                            reply_token=event.reply_token,
                            messages=[
                                TextMessage(text="最後，想一想：\n\n你覺得居民自己做設施，對這個公園是加分還是破壞？為什麼呢？\n\n若能替這座公園增減設施，你會做什麼選擇呢？"),
                                TextMessage(text="💬用文字跟我說說為什麼吧！")
                            ]
                        ) 
                    )
                    state["sub_step"] = "waiting_opinion"

                else:
                    reminder = "請再傳一張照片喔" if "found_pic" not in user_state[user_id] else "請再補充一句功能說明文字"
                    line_bot_api.reply_message_with_http_info(
                        ReplyMessageRequest(
                            reply_token=event.reply_token,
                            messages=[TextMessage(text=reminder)]
                        )
                    )


            # 🔹 最後意見回覆
            elif state["sub_step"] == "waiting_opinion" and user_text:
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[
                            TextMessage(text="感謝你的分享！光與身體的對話在這裡告一段落。\n\n你即將走到今晚冒險的終點，請回到最初集合的地方。\n\n那裡，是今晚的起點也是終點。"),
                            TextMessage(text="▶️抵達後請點選選單：\n『終點』，讓我知道你到了。")
                        ]
                    )
                )   
                state["main_step"] = "final"
                state["sub_step"] = "waiting_arrival"

            
        #終點
        elif state["main_step"] == "final":
            if state["sub_step"] == "waiting_arrival" and user_text == "我到終點了":
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                    reply_token=event.reply_token,
                    messages=[
                        TextMessage(text="今夜的冒險即將進入尾聲！\n回到最初的起點，現在需要你做以下兩件事："),
                        TextMessage(text=" 1. 在心裡重播今晚最深刻的畫面。\n\n2. 以訊息回覆我：\n那些今晚令你感到驚喜的「以前沒發現的東西」是哪些？")
                        ]
                    )
                )
                state["sub_step"] = "waiting_memory_point"

            elif state["sub_step"] == "waiting_memory_point" and user_text:
                user_state[user_id]["memory_point_desc"] = user_text
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                    reply_token=event.reply_token,
                    messages=[
                        TextMessage(text="謝謝你的同行。你的回答會和今晚所有參與者的光，一起編成一首「夜河之詩」。"),
                        TemplateMessage(
                                alt_text="準備好了嗎！",
                                template=ButtonsTemplate(
                                    title="準備好了嗎！",
                                    text='請點選開始⬇️',
                                    actions=[
                                        MessageAction(label='開始', text='開始')
                                    ]
                                )
                            )
                        ]
                    )
                )
                state["sub_step"] = "waiting_response"
            
            elif state["sub_step"] == "waiting_response" and user_text == "開始":
                feeling = user_state[user_id].get("feeling", "起點")
                drawing_desc = user_state[user_id].get("drawing_desc", "點一")
                monstername = user_state[user_id].get("monstername", "點二")
                discover = user_state[user_id].get("discover", "點三")
                sign = user_state[user_id].get("sign", "點四")
                pe = user_state[user_id].get("pe", "點五")

                poem =(
                    f"🌙《夜遊興仁・你的詩》🌙\n\n"
                    f"今夜\n以一盞燈啟程\n以『{feeling}』推開夜的門\n\n"
                    f"在光之亭抬頭\n畫下『{drawing_desc}』\n在夜影間顫動、回應\n\n"
                    f"在遊樂器材區\n和影子變成『{monstername}』\n在地面遊走、伸展\n彷彿公園有了心跳\n\n"
                    f"走上尋光路\n關燈、再開燈\n看見原本沒注意到的『{discover}』\n安靜地提醒我\n夜裡的世界其實從未睡著\n\n"
                    f"代表著『{sign}』旅人啊！\n"
                    f"今晚的光\n不只照亮了路\n被活動到的『{pe}』\n也照亮了靜默的設施\n\n"
                    f"你我的光\n就是河流在夜裡的歌聲\n是夜的語言"
                )

                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                    reply_token=event.reply_token,
                    messages=[
                        TextMessage(text="✨謝謝你完成夜遊興仁！這是屬於你的夜晚小詩："),
                        TextMessage(text = poem),
                        TextMessage(text="今晚的風與光，能與你同行，真好。\n\n夜河要在這裡繼續流動，而你也該回到屬於自己的夜裡。\n但若哪天想再聽見我的聲音，就回來吧。\n\n興仁的夜，會記得你。"),
                        TextMessage(text="以下是此次活動的回饋問卷：\nhttps://forms.gle/WPnmQwmfKoawdxEY6\n\n再次感謝你的參與！")
                        ]   
                    )
                )
                state["main_step"] = "End"
                state["sub_step"] = None


       #下面還沒
        elif user_text == '探險地圖':
            url = request.url_root + '/static/quokka.jpg'
            url = url.replace("http","https")
            app.logger.info("url-" + url)
            line_bot_api.reply_message_with_http_info(
                ReplyMessageRequest(
                    reply_token=event.reply_token,
                    messages=[
                        ImageMessage(original_content_url=url, preview_image_url=url)
                    ]
                )
            )

        else:
            line_bot_api.reply_message_with_http_info(
                ReplyMessageRequest(
                    reply_token=event.reply_token,
                    messages=[
                        TextMessage(text="又錯了")
                        ]
                    )
                )
            print(f"⚠️ 沒有進入任何流程邏輯。main_step: {state['main_step']}, sub_step: {state['sub_step']}, text: {user_text}")

if __name__ == "__main__":
    app.run()