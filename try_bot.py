from cinebot.assistant import Assistant

bot = Assistant(max_messages=4)
for question in ["Hola, soy Leo.", "¿Me recomiendas una comedia?",
                 "¿Y una de terror?"]:
    bot.ask(question)
    asked = [m["content"] for m in bot.messages if m["role"] == "user"]
    print(len(bot.messages), "mensajes:", asked)
