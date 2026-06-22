import os
import telebot
import cv2
import numpy as np

BOT_TOKEN = os.environ.get('BOT_TOKEN', '8843070231:AAEkYCF...') # የራስህን ቶከን እዚህ መተካት ትችላለህ
ADMIN_ID = 5894033157  # ያንተ ትክክለኛ አይዲ ተቆልፏል!

bot = telebot.TeleBot(BOT_TOKEN)
bot.delete_webhook()

CARD_WIDTH = 1016
CARD_HEIGHT = 638
user_sessions = {}

print("🚀 የፋይዳ Auto-Crop ቦት በሰርቨር ላይ በተሳካ ሁኔታ ተነስቷል!")

def auto_crop_fayda(image_path):
    img = cv2.imread(image_path)
    h, w, _ = img.shape
    ymin, ymax = int(h * 0.12), int(h * 0.82)
    xmin, xmax = int(w * 0.05), int(w * 0.95)
    cropped = img[ymin:ymax, xmin:xmax]
    resized = cv2.resize(cropped, (CARD_WIDTH, CARD_HEIGHT), interpolation=cv2.INTER_CUBIC)
    kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
    return cv2.filter2D(resized, -1, kernel)

@bot.message_handler(func=lambda m: m.chat.id != ADMIN_ID)
def block_others(message):
    bot.reply_to(message, "ይቅርታ፣ ይህ ቦት የግል (Private) ስለሆነ መጠቀም አይችሉም! ❌")

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "ሰላም ቶፊቅ 👋\nእንኳን ወደ ፋይዳ ፕሮፌሽናል Auto-Crop ቦት በሰላም መጣህ!\n\n"
                          "አሰራር፦\n1. መጀመሪያ የፊት ገጽ ስክሪንሻት ላክልኝ。\n"
                          "2. በመቀጠል የጀርባውን ገጽ ስክሪንሻት ላክልኝ。\n\n"
                          "ጥራቱን አሳድጌ በፋይል (Document) እመልስልሃለሁ!")

@bot.message_handler(content_types=['photo', 'document'])
def handle_fayda_images(message):
    chat_id = message.chat.id
    if message.content_type == 'photo':
        file_id = message.photo[-1].file_id
    else:
        file_id = message.document.file_id

    file_info = bot.get_file(file_id)
    downloaded_file = bot.download_file(file_info.file_path)
    
    input_path = f"input_{chat_id}_{file_id[:5]}.png"
    with open(input_path, 'wb') as f:
        f.write(downloaded_file)

    if chat_id not in user_sessions:
        user_sessions[chat_id] = {'front_path': input_path, 'temp_files': [input_path]}
        bot.reply_to(message, "📥 የፊተኛው ስክሪንሻት ደርሶኛል! አሁን ደግሞ የጀርባውን ስክሪንሻት ላክልኝ።")
    else:
        bot.reply_to(message, "🔄 አውቶማቲክ ክሮፕ እያደረግኩና ጥራቱን እየጨመርኩ ነው...")
        front_path = user_sessions[chat_id]['front_path']
        back_path = input_path
        user_sessions[chat_id]['temp_files'].append(input_path)

        try:
            front_card = auto_crop_fayda(front_path)
            back_card = auto_crop_fayda(back_path)
            back_card_flipped = cv2.rotate(back_card, cv2.ROTATE_180)

            canvas_width = (CARD_WIDTH * 2) + 200
            canvas_height = CARD_HEIGHT + 200
            canvas = np.ones((canvas_height, canvas_width, 3), dtype=np.uint8) * 255

            canvas[100:100+CARD_HEIGHT, 50:50+CARD_WIDTH] = back_card_flipped
            canvas[100:100+CARD_HEIGHT, CARD_WIDTH+150:CARD_WIDTH+150+CARD_WIDTH] = front_card

            output_filename = f"Fayda_Perfect_Print_{chat_id}.png"
            cv2.imwrite(output_filename, canvas, [cv2.IMWRITE_PNG_COMPRESSION, 0])

            with open(output_filename, 'rb') as doc:
                bot.send_document(chat_id, doc, caption="✅ የፋይዳ ካርዱ በከፍተኛ ጥራት ተቆርጦና ተቀናጅቶ በፋይል ተዘጋጅቷል!")

        except Exception as e:
            bot.reply_to(message, f"❌ ስህተት አጋጥሟል፦ {str(e)}")

        for temp_f in user_sessions[chat_id]['temp_files']:
            if os.path.exists(temp_f):
                os.remove(temp_f)
        if os.path.exists(output_filename):
            os.remove(output_filename)
        del user_sessions[chat_id]

bot.infinity_polling()
