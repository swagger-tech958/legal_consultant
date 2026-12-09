import json
import os
import re
import threading
from kivy.config import Config

Config.set("graphics", "width", "400")
Config.set("graphics", "height", "780")

from kivy.lang import Builder
from kivy.clock import Clock
from kivy.core.clipboard import Clipboard
from kivy.metrics import dp
from kivy.properties import StringProperty, BooleanProperty, NumericProperty
from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton
from kivymd.toast import toast

from ai_engine import LegalAIEngine
from database import ChatDatabase

WELCOME_MESSAGE = (
    "Здравствуйте! Я ваш оффлайн юридический консультант.\n"
    "Опишите спорную ситуацию — я помогу подобрать аргументы и статьи законов РФ."
)


class MessageBubble(MDBoxLayout):
    text = StringProperty("")
    is_user = BooleanProperty(True)


class ChatHistoryItem(MDBoxLayout):
    chat_id = NumericProperty(0)
    title = StringProperty("")
    date_str = StringProperty("")
    is_active = BooleanProperty(False)


class LegalAssistantApp(MDApp):
    dialog = None
    current_chat_id = None
    is_first_user_msg = True
    claim_type = "zpp"

    def build(self):
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "BlueGray"
        self.theme_cls.accent_palette = "Amber"

        self.db = ChatDatabase()
        self.ai_engine = LegalAIEngine()
        return Builder.load_file("design.kv")

    def on_start(self):
        self.load_sos_guides()
        self.set_claim_type("zpp")
        chats = self.db.get_all_chats()
        if chats:
            self.switch_chat(chats[0][0])
        else:
            self.create_new_chat()

    # --- УПРАВЛЕНИЕ ЧАТАМИ (SQLite) ---

    def refresh_drawer_list(self):
        drawer_list = self.root.ids.chats_drawer_list
        drawer_list.clear_widgets()
        for chat_id, title, date_str in self.db.get_all_chats():
            item = ChatHistoryItem(
                chat_id=chat_id,
                title=title,
                date_str=date_str,
                is_active=(chat_id == self.current_chat_id),
            )
            drawer_list.add_widget(item)

    def create_new_chat(self):
        self.current_chat_id = self.db.create_chat("Новая консультация")
        self.is_first_user_msg = True
        self.ai_engine.reset_history()

        self.root.ids.chat_history.clear_widgets()
        self.db.add_message(self.current_chat_id, is_user=False, content=WELCOME_MESSAGE)
        self.add_message_widget(WELCOME_MESSAGE, is_user=False)
        self.refresh_drawer_list()

    def switch_chat(self, chat_id: int):
        self.current_chat_id = chat_id
        self.root.ids.chat_history.clear_widgets()

        messages = self.db.get_messages(chat_id)
        user_msgs = [m for m in messages if m[0]]
        self.is_first_user_msg = len(user_msgs) == 0

        for is_user, content in messages:
            self.add_message_widget(content, is_user=is_user)

        self.ai_engine.load_history(messages[1:] if len(messages) > 1 else [])
        self.refresh_drawer_list()
        self.root.ids.nav_drawer.set_state("close")

    def delete_chat(self, chat_id: int):
        self.db.delete_chat(chat_id)
        chats = self.db.get_all_chats()
        if not chats:
            self.create_new_chat()
        elif chat_id == self.current_chat_id:
            self.switch_chat(chats[0][0])
        else:
            self.refresh_drawer_list()

    # --- ОТПРАВКА И ОТОБРАЖЕНИЕ СООБЩЕНИЙ ---

    def add_message_widget(self, text: str, is_user: bool):
        chat_history = self.root.ids.chat_history
        bubble = MessageBubble(text=text, is_user=is_user)
        chat_history.add_widget(bubble)
        Clock.schedule_once(lambda dt: setattr(self.root.ids.chat_scroll, "scroll_y", 0), 0.1)

    def send_message(self):
        user_input = self.root.ids.user_input
        text = user_input.text.strip()
        if not text:
            return

        self.db.add_message(self.current_chat_id, is_user=True, content=text)
        self.add_message_widget(text, is_user=True)
        user_input.text = ""

        if self.is_first_user_msg:
            self.db.update_chat_title(self.current_chat_id, text)
            self.is_first_user_msg = False
            self.refresh_drawer_list()

        self.root.ids.status_label.text = "Юрист анализирует ситуацию..."
        threading.Thread(target=self._process_ai_response, args=(text,), daemon=True).start()

    def _process_ai_response(self, query: str):
        response = self.ai_engine.ask(query)
        Clock.schedule_once(lambda dt: self._on_ai_done(response))

    def _on_ai_done(self, response: str):
        self.root.ids.status_label.text = ""
        self.db.add_message(self.current_chat_id, is_user=False, content=response)
        self.add_message_widget(response, is_user=False)

    # --- КОПИРОВАНИЕ ---

    def copy_text(self, raw_text: str):
        clean_text = re.sub(r"\[/?[bi]\]", "", raw_text)
        Clipboard.copy(clean_text)
        toast("Текст скопирован в буфер обмена")

    # --- ДИНАМИЧЕСКАЯ ЗАГРУЗКА SOS-ПАМЯТОК ИЗ JSON ---

    def load_sos_guides(self):
        sos_path = os.path.join("data", "sos_guides.json")
        if not os.path.exists(sos_path):
            return

        with open(sos_path, "r", encoding="utf-8") as f:
            guides = json.load(f)

        sos_list = self.root.ids.sos_list
        for item in guides:
            card = MDCard(
                orientation="vertical",
                size_hint_y=None,
                height=dp(105),
                padding=dp(14),
                radius=[dp(12)],
                md_bg_color=(0.18, 0.20, 0.25, 1),
            )
            title_lbl = MDLabel(text=item["title"], font_style="Subtitle1", bold=True)
            sub_lbl = MDLabel(
                text=item["subtitle"],
                font_style="Caption",
                theme_text_color="Secondary",
            )
            card.add_widget(title_lbl)
            card.add_widget(sub_lbl)
            card.bind(
                on_release=lambda x, t=item["title"], c=item["content"]: self.open_sos_detail(t, c)
            )
            sos_list.add_widget(card)

    def open_sos_detail(self, title: str, content: str):
        if self.dialog:
            self.dialog.dismiss()
        self.dialog = MDDialog(
            title=title,
            text=content,
            buttons=[
                MDFlatButton(
                    text="СКОПИРОВАТЬ",
                    theme_text_color="Custom",
                    text_color=self.theme_cls.accent_color,
                    on_release=lambda x: self.copy_text(content),
                ),
                MDFlatButton(
                    text="ПОНЯТНО",
                    theme_text_color="Custom",
                    text_color=self.theme_cls.primary_light,
                    on_release=lambda x: self.dialog.dismiss(),
                ),
            ],
        )
        self.dialog.open()

    # --- ГЕНЕРАТОР ПРЕТЕНЗИЙ ---

    def set_claim_type(self, claim_type: str):
        self.claim_type = claim_type
        buttons = {
            "zpp": self.root.ids.btn_type_zpp,
            "gk": self.root.ids.btn_type_gk,
            "rent": self.root.ids.btn_type_rent,
        }
        for key, btn in buttons.items():
            if key == claim_type:
                btn.md_bg_color = self.theme_cls.primary_color
                btn.text_color = (1, 1, 1, 1)
            else:
                btn.md_bg_color = (0, 0, 0, 0)
                btn.text_color = self.theme_cls.primary_light

    def generate_claim(self):
        sender = self.root.ids.doc_sender.text.strip() or "[Ваше ФИО]"
        recipient = self.root.ids.doc_recipient.text.strip() or "[Наименование организации / ФИО]"
        issue = self.root.ids.doc_issue.text.strip() or "[Описание нарушения и сумма требований]"

        if self.claim_type == "gk":
            basis = (
                "На основании ст. 309, 310, 393 ГК РФ требую надлежаще исполнить обязательства "
                "и/или возместить причинённые убытки в течение 10 календарных дней с момента "
                "получения настоящей претензии."
            )
            footer = (
                "В случае неудовлетворения требований в указанный срок оставляю за собой право "
                "обратиться в суд за защитой нарушенных прав."
            )
        elif self.claim_type == "rent":
            basis = (
                "На основании ст. 606, 614, 309 ГК РФ требую устранить нарушения условий договора "
                "аренды / произвести перерасчёт необоснованных начислений в течение 10 календарных дней."
            )
            footer = "При отказе или оставлении претензии без ответа буду вынужден обратиться в суд."
        else:
            basis = (
                "На основании ст. 16, 29, 31 Закона РФ «О защите прав потребителей» требую "
                "устранить нарушения и вернуть денежные средства в течение 10 календарных дней."
            )
            footer = "В противном случае оставляю за собой право обратиться в Роспотребнадзор и суд."

        template = (
            f"Кому: {recipient}\n"
            f"От: {sender}\n\n"
            f"ДОСУДЕБНАЯ ПРЕТЕНЗИЯ\n\n"
            f"Суть обращения: {issue}.\n"
            f"{basis}\n\n"
            f"{footer}"
        )
        self.root.ids.doc_result.text = template


if __name__ == "__main__":
    LegalAssistantApp().run()