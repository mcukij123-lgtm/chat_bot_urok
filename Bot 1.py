import json, os, random, re


class Chatbot:
    def __init__(
        self,
        name: str = "Райм",
        style: str = "дружній",
        user_file: str = "user_data.json",
    ):
        self.name = name
        self.style = style
        self.user_file = user_file
        self.jokes = [
            "-Чому програмісти плутають Гелловін і Різдво? – Бо Oct 31 == Dec 25.",
            "Програміст заходить у бар, замовляє 1 кухоль пива, 0 кухлів пива, 999999999 кухлів пива, -1 кухоль пива, і запитує, де тут туалет? Бар згорає.",
            "У коді немає багів — є лише незадокументовані фічі, які раптово активуються під час демонстрації проєкту.",
            "Коли код працює з першого разу без жодної помилки у Visual Studio, стає ще страшніше, ніж коли вилітає 50 червоних попереджень.",
        ]
        # Теми -> ключові слова / фрази
        self.topics = {
            "greeting": ["привіт", "вітаю", "добрий вечір", "hello", "hi"],
            "joke": ["жарт", "пожартуй", "смішне", "joke"],
            "help": ["допомога", "команди", "допоможи", "help"],
            "exit": ["вихід", "бувай", "до зустрічі", "exit", "q"],
        }
        # Тема -> список можливих відповідей
        self.responses = {
            "greeting": [
                "Привіт! Як справи?",
                "Вітаю! Чим можу допомогти?",
                "Ку-ку! Готовий до роботи.",
            ],
            "joke": self.jokes,
            "help": [
                "Доступні команди: 'привіт', 'вітаю', 'добрий вечір', 'hello', 'жарт', 'допомога', 'вихід'."
            ],
            "exit": [
                "До зустрічі! Було приємно поспілкуватися.",
                "Бувай! Заходь ще, коли знадобиться допомога.",
            ],
            "unknown": [
                "Ой, я тебе не зрозумів. Напиши 'допомога', щоб побачити список команд.",
                "Хм, цікава фраза, але я ще не знаю, що на неї відповісти.",
            ],
        }
        self.unknown_phrases: list[str] = []
        self.user = {
            "name": "Ти",
            "favorite": None,
            "visits": 1,
        }

    def _clean_text(self, user_text: str) -> str:
        return re.sub(r"[^\w\s]", " ", user_text.lower()).strip()

    def analyze(self, user_text: str) -> str:
        cleaned = self._clean_text(user_text)
        words = cleaned.split()

        best_topic = "unknown"
        best_score = 0

        for topic, keywords in self.topics.items():
            score = 0
            for kw in keywords:
                kw_clean = kw.lower().strip()
                if " " in kw_clean:
                    if kw_clean in cleaned:
                        score += 1
                else:
                    if kw_clean in words:
                        score += 1

            if score > best_score:
                best_score = score
                best_topic = topic

        return best_topic

    def get_response(self, user_text: str) -> str:
        topic = self.analyze(user_text)
        if topic == "unknown" and user_text.strip():
            self.unknown_phrases.append(user_text.strip())
        return random.choice(self.responses[topic])

    def is_exit(self, user_text: str) -> bool:
        return self.analyze(user_text) == "exit"

    def get_unknown_report(self) -> str:
        if not self.unknown_phrases:
            return "Невідомих фраз під час сесії не було."
        items = "\n".join(f"  - {phrase}" for phrase in self.unknown_phrases)
        return f"Невідомі фрази ({len(self.unknown_phrases)}):\n{items}"

    def load_user(self):
        if not os.path.exists(self.user_file):
            return None
        try:
            with open(self.user_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return None

    def save_user(self) -> None:
        with open(self.user_file, "w", encoding="utf-8") as f:
            json.dump(self.user, f, ensure_ascii=False, indent=2)

    def first_meeting(self) -> None:
        print(f"Привіт, здається, ми ще не знайомі. Мене звати {self.name}. А тебе?")
        user_name = input("Напиши тільки ім'я: ").strip()
        if user_name:
            self.user["name"] = user_name
        self.user["visits"] = 1
        self.save_user()
        print(f"Приємно познайомитися, {self.user['name']}. Я це запам'ятаю.")

    def run_tests(self) -> None:
        test_cases = [
            ("привіт", "greeting"),
            ("добрий вечір, Райме", "greeting"),
            ("розкажи жарт будь ласка", "joke"),
            ("мені потрібна допомога", "help"),
            ("q", "exit"),
            ("хочу вихід з програми", "exit"),
            ("кавун", "unknown"),
            ("привіт і жарт", "greeting"),
            ("жарт, а потім ще один жарт", "joke"),
            ("щось зовсім незрозуміле", "unknown"),
        ]

        print("\n=== ТАБЛИЦЯ ТЕСТІВ (10 ФРАЗ) ===")
        print(f"{'Фраза':<30} | {'Очікувана':<10} | {'Отримано':<10} | {'Статус'}")
        print("-" * 64)

        for phrase, expected in test_cases:
            actual = self.analyze(phrase)
            status = "✓" if actual == expected else "✗"
            print(f"{phrase:<30} | {expected:<10} | {actual:<10} | {status}")

        self.unknown_phrases.clear()
        print("-" * 64 + "\n")

    def main(self) -> None:
        self.run_tests()
        print(f"Hello! My name is {self.name}. Напиши 'допомога' або 'вихід'.")

        loaded = self.load_user()
        if loaded is None:
            self.first_meeting()
        else:
            self.user.update(loaded)
            self.user["visits"] = self.user.get("visits", 0) + 1
            self.save_user()
            print(f"Вітаю тебе, {self.user['name']}! Візит №{self.user['visits']}")

        while True:
            user_text = input("Ти: ")
            reply = self.get_response(user_text)
            print(f"{self.name}: {reply}")

            if self.is_exit(user_text):
                print(f"{self.name}: {self.get_unknown_report()}")
                break


if __name__ == "__main__":
    chat_bot = Chatbot(name="Райм")
    chat_bot.main()