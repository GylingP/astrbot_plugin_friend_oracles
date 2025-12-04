from astrbot.api.star import Context, register, Star
from astrbot.api.event import filter, AstrMessageEvent,MessageEventResult
from astrbot.core.star.filter.permission import PermissionType
from astrbot.core.message.components import Image
from astrbot.api import AstrBotConfig
import random
import httpx
import os
from datetime import datetime

@register("friend-oracles", "Gyling", "获取皊猫猫亲友语录", "0.0.2")
class AdaptiveHandler(Star):

    def __init__(self, context: Context, config: AstrBotConfig): # AstrBotConfig 继承自 Dict，拥有字典的所有方法
        super().__init__(context)
        self.config = config

    @filter.command("蝈曰")
    async def get_cs_image(self, event: AstrMessageEvent, keyword: str):
        event.set_result(MessageEventResult().message("该指令已废弃，请使用 `语录 蝈蝈 <关键词>` 代替。"))
        event.stop_event()
        return

    @filter.command("随机蝈曰")
    async def random_img(self, event: AstrMessageEvent):
        event.set_result(MessageEventResult().message("该指令已废弃，请使用 `语录 蝈蝈` 代替。"))
        event.stop_event()
        return

    @filter.command("语录")
    async def get_oracle(self, event: AstrMessageEvent, alias: str, keyword: str = None):

        if not alias:
            event.set_result(MessageEventResult().message("请输入名字，例如：语录 蝈蝈 <关键词可选>"))
            event.stop_event()
            return
        
        base_url = "https://www.gpcat.top"
        
        group_id = event.get_group_id()
        white_list = self.config.get("nsfw_group_list", []) 

        if group_id and group_id not in white_list:   
            if keyword:
                url = f"{base_url}/apis/oracles/furry/{alias}/{keyword}?nsfw=false"
            else:
                url = f"{base_url}/apis/oracles/furry/{alias}?nsfw=false"
        else:
            if keyword:
                url = f"{base_url}/apis/oracles/furry/{alias}/{keyword}"
            else:
                url = f"{base_url}/apis/oracles/furry/{alias}"

        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.get(url)

            if resp.status_code == 200 and resp.headers.get("content-type", "").startswith("image"):
                tmp_path = os.path.join(os.path.dirname(__file__), f"oracle_{random.randint(1,10)}.jpg")
                with open(tmp_path, "wb") as f:
                    f.write(resp.content)
                event.set_result(MessageEventResult().file_image(tmp_path))
            else:
                msg = "未找到该语录或接口异常。"
                if resp.status_code == 404:
                    msg = "未找到对应的语录，请确认名字或关键词。"
                event.set_result(MessageEventResult().message(msg))
        except Exception as e:
            event.set_result(MessageEventResult().message(f"API请求异常: {e}"))

        event.stop_event()


    @filter.command("随机语录")
    async def random_oracle(self, event: AstrMessageEvent):
        group_id = event.get_group_id()
        
        if not group_id:
            event.set_result(MessageEventResult().message("“随机语录”仅支持在群聊中使用。"))
            event.stop_event()
            return

        base_url = "https://www.gpcat.top"
        url = f"{base_url}/apis/oracles/group/{group_id}"

        white_list = self.config.get("nsfw_group_list", []) 
        if group_id not in white_list :
            url = url + "?nsfw=false"

        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.get(url)

            if resp.status_code == 200 and resp.headers.get("content-type", "").startswith("image"):
                tmp_path = os.path.join(os.path.dirname(__file__), f"group_oracle_{random.randint(1,10)}.jpg")
                with open(tmp_path, "wb") as f:
                    f.write(resp.content)
                event.set_result(MessageEventResult().file_image(tmp_path))
            else:
                msg = "未获取到群语录，或接口返回异常。"
                if resp.status_code == 404:
                    msg = "该群尚未关联任何语录用户。"
                event.set_result(MessageEventResult().message(msg))
        except Exception as e:
            event.set_result(MessageEventResult().message(f"API请求异常: {e}"))

        event.stop_event()