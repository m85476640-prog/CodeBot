import discord
from discord import app_commands
from discord.ext import commands, tasks
import asyncio
import json
import os
import random
import time
import sys
import io
import traceback
from datetime import datetime, timedelta
from typing import Optional
import re
import textwrap
import subprocess
import tempfile

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="/", intents=intents, help_command=None)

DATA_FILE = "data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"users": {}, "duels": {}, "boss": None, "daily_challenge": None, "last_challenge_date": None, "bot_messages": {}}

def save_data():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

data = load_data()

CHALLENGES = {
    "easy": [
        {
            "title": "عكس النص",
            "description": "اكتب دالة `solve(s)` تستقبل نص وترجعه معكوس بدون استخدام reverse أو [::-1]",
            "test_cases": [
                {"input": "hello", "output": "olleh"},
                {"input": "world", "output": "dlrow"},
                {"input": "abc", "output": "cba"},
                {"input": "a", "output": "a"},
                {"input": "", "output": ""}
            ],
            "xp": 30
        },
        {
            "title": "عد الحروف المتحركة",
            "description": "اكتب دالة `solve(s)` تستقبل نص وترجع عدد الحروف المتحركة (a, e, i, o, u) كبيرة وصغيرة",
            "test_cases": [
                {"input": "hello", "output": "2"},
                {"input": "AEIOU", "output": "5"},
                {"input": "xyz", "output": "0"},
                {"input": "Beautiful", "output": "5"}
            ],
            "xp": 30
        },
        {
            "title": "مجموع الأرقام",
            "description": "اكتب دالة `solve(n)` تستقبل رقم وترجع مجموع أرقامه",
            "test_cases": [
                {"input": "123", "output": "6"},
                {"input": "999", "output": "27"},
                {"input": "0", "output": "0"},
                {"input": "10", "output": "1"}
            ],
            "xp": 30
        },
        {
            "title": "هل الرقم زوجي؟",
            "description": "اكتب دالة `solve(n)` تستقبل رقم وترجع 'even' لو زوجي و 'odd' لو فردي",
            "test_cases": [
                {"input": "4", "output": "even"},
                {"input": "7", "output": "odd"},
                {"input": "0", "output": "even"},
                {"input": "13", "output": "odd"}
            ],
            "xp": 25
        },
        {
            "title": "أكبر رقم في قائمة",
            "description": "اكتب دالة `solve(s)` تستقبل أرقام مفصولة بفاصلة وترجع أكبر رقم",
            "test_cases": [
                {"input": "1,5,3,9,2", "output": "9"},
                {"input": "10,20,30", "output": "30"},
                {"input": "7", "output": "7"},
                {"input": "-1,-5,-3", "output": "-1"}
            ],
            "xp": 25
        },
        {
            "title": "عد الكلمات",
            "description": "اكتب دالة `solve(s)` تستقبل جملة وترجع عدد الكلمات فيها",
            "test_cases": [
                {"input": "hello world", "output": "2"},
                {"input": "I love programming", "output": "3"},
                {"input": "one", "output": "1"},
                {"input": "a b c d e", "output": "5"}
            ],
            "xp": 25
        }
    ],
    "medium": [
        {
            "title": "FizzBuzz مخصص",
            "description": "اكتب دالة `solve(n)` ترجع قائمة من 1 لـ n مفصولة بفاصلة: اذا الرقم يقبل القسمة على 3 اكتب Fizz، على 5 اكتب Buzz، على 3 و 5 اكتب FizzBuzz، غير كذا الرقم نفسه",
            "test_cases": [
                {"input": "5", "output": "1,2,Fizz,4,Buzz"},
                {"input": "15", "output": "1,2,Fizz,4,Buzz,Fizz,7,8,Fizz,Buzz,11,Fizz,13,14,FizzBuzz"},
                {"input": "3", "output": "1,2,Fizz"}
            ],
            "xp": 60
        },
        {
            "title": "Palindrome تحقق",
            "description": "اكتب دالة `solve(s)` تستقبل نص وترجع 'true' لو النص palindrome (يُقرأ من اليمين واليسار بنفس الطريقة) و 'false' لو لا. تجاهل المسافات والحروف الكبيرة",
            "test_cases": [
                {"input": "racecar", "output": "true"},
                {"input": "hello", "output": "false"},
                {"input": "A man a plan a canal Panama", "output": "true"},
                {"input": "Was It A Rat I Saw", "output": "true"}
            ],
            "xp": 60
        },
        {
            "title": "ضغط النص",
            "description": "اكتب دالة `solve(s)` تضغط النص بحيث الحروف المتكررة المتتالية تُكتب مرة واحدة مع عددها. لو الحرف مرة واحدة لا تكتب رقم",
            "test_cases": [
                {"input": "aabcccccaaa", "output": "a2bc5a3"},
                {"input": "abc", "output": "abc"},
                {"input": "aabb", "output": "a2b2"},
                {"input": "aaaa", "output": "a4"}
            ],
            "xp": 65
        },
        {
            "title": "أرقام فيبوناتشي",
            "description": "اكتب دالة `solve(n)` ترجع أول n أرقام من سلسلة فيبوناتشي مفصولة بفاصلة",
            "test_cases": [
                {"input": "5", "output": "0,1,1,2,3"},
                {"input": "8", "output": "0,1,1,2,3,5,8,13"},
                {"input": "1", "output": "0"},
                {"input": "2", "output": "0,1"}
            ],
            "xp": 55
        },
        {
            "title": "ترتيب الأرقام",
            "description": "اكتب دالة `solve(s)` تستقبل أرقام مفصولة بفاصلة وترجعها مرتبة تصاعدياً بدون استخدام sort أو sorted",
            "test_cases": [
                {"input": "5,3,1,4,2", "output": "1,2,3,4,5"},
                {"input": "9,1,5", "output": "1,5,9"},
                {"input": "1", "output": "1"},
                {"input": "3,3,1", "output": "1,3,3"}
            ],
            "xp": 60
        }
    ],
    "hard": [
        {
            "title": "أطول سلسلة فرعية بدون تكرار",
            "description": "اكتب دالة `solve(s)` ترجع طول أطول سلسلة فرعية متتالية بدون حروف مكررة",
            "test_cases": [
                {"input": "abcabcbb", "output": "3"},
                {"input": "bbbbb", "output": "1"},
                {"input": "pwwkew", "output": "3"},
                {"input": "abcdef", "output": "6"}
            ],
            "xp": 100
        },
        {
            "title": "الأقواس المتوازنة",
            "description": "اكتب دالة `solve(s)` تستقبل نص فيه أقواس (){}[] وترجع 'true' لو متوازنة و 'false' لو لا",
            "test_cases": [
                {"input": "()[]{}", "output": "true"},
                {"input": "(]", "output": "false"},
                {"input": "([{}])", "output": "true"},
                {"input": "((()))", "output": "true"},
                {"input": "{[}]", "output": "false"},
                {"input": "", "output": "true"}
            ],
            "xp": 100
        },
        {
            "title": "تحويل أرقام رومانية",
            "description": "اكتب دالة `solve(s)` تستقبل رقم روماني وترجع قيمته العددية",
            "test_cases": [
                {"input": "III", "output": "3"},
                {"input": "IV", "output": "4"},
                {"input": "IX", "output": "9"},
                {"input": "XLII", "output": "42"},
                {"input": "MCMXCIV", "output": "1994"}
            ],
            "xp": 100
        },
        {
            "title": "أعداد أولية",
            "description": "اكتب دالة `solve(n)` ترجع جميع الأعداد الأولية من 2 إلى n مفصولة بفاصلة",
            "test_cases": [
                {"input": "10", "output": "2,3,5,7"},
                {"input": "20", "output": "2,3,5,7,11,13,17,19"},
                {"input": "2", "output": "2"},
                {"input": "1", "output": ""}
            ],
            "xp": 90
        }
    ]
}

BOSS_CHALLENGES = [
    {
        "title": "🐉 التنين الخوارزمي",
        "description": "اكتب دالة `solve(s)` تستقبل أرقام مفصولة بفاصلة وترجع أطول سلسلة فرعية متزايدة (طولها فقط). حجم المدخل يوصل لـ 10^4",
        "test_cases": [
            {"input": "10,9,2,5,3,7,101,18", "output": "4"},
            {"input": "0,1,0,3,2,3", "output": "4"},
            {"input": "7,7,7,7", "output": "1"},
            {"input": "1,2,3,4,5", "output": "5"}
        ],
        "hp": 500,
        "xp_reward": 200,
        "coins_reward": 500
    },
    {
        "title": "🧙‍♂️ ساحر المصفوفات",
        "description": "اكتب دالة `solve(s)` تستقبل مصفوفة مسطحة (أرقام مفصولة بفاصلة) وحجمها n×n حيث n أول رقم. ارجع مجموع القطر الرئيسي",
        "test_cases": [
            {"input": "3,1,2,3,4,5,6,7,8,9", "output": "15"},
            {"input": "2,1,2,3,4", "output": "5"},
            {"input": "1,5", "output": "5"}
        ],
        "hp": 400,
        "xp_reward": 150,
        "coins_reward": 400
    },
    {
        "title": "👾 وحش البيانات",
        "description": "اكتب دالة `solve(s)` تستقبل نص وترجع أكثر حرف تكراراً وعدد تكراراته بالشكل 'حرف:عدد'. لو تساووا رجع الأول أبجدياً",
        "test_cases": [
            {"input": "aabbbcc", "output": "b:3"},
            {"input": "hello", "output": "l:2"},
            {"input": "aabb", "output": "a:2"},
            {"input": "z", "output": "z:1"}
        ],
        "hp": 350,
        "xp_reward": 130,
        "coins_reward": 350
    }
]

LEVEL_THRESHOLDS = [0, 50, 120, 220, 350, 520, 740, 1010, 1340, 1740, 2200, 2750, 3400, 4150, 5000, 6000, 7200, 8600, 10200, 12000, 14000]

LEVEL_TITLES = {
    0: "مبتدئ 🌱",
    1: "متعلم 📚",
    2: "مبرمج مبتدئ 💻",
    3: "مبرمج 🖥️",
    4: "مبرمج متوسط ⚡",
    5: "مطور 🔧",
    6: "مطور متقدم 🛠️",
    7: "خبير 🎯",
    8: "خبير متقدم 🏅",
    9: "محترف 🥇",
    10: "محترف متقدم 💎",
    11: "ماستر 👑",
    12: "ماستر متقدم 🌟",
    13: "أسطورة ⭐",
    14: "أسطورة متقدم 🔥",
    15: "إله البرمجة 🏆",
    16: "إله البرمجة المتقدم 💫",
    17: "خارق 🌈",
    18: "خارق متقدم ✨",
    19: "الأعلى 🎆",
    20: "لا يُهزم 🏛️"
}

def get_user(user_id):
    uid = str(user_id)
    if uid not in data["users"]:
        data["users"][uid] = {
            "xp": 0,
            "level": 0,
            "coins": 100,
            "solved": [],
            "streak": 0,
            "last_solve_date": None,
            "duels_won": 0,
            "duels_lost": 0,
            "boss_damage": 0,
            "badges": [],
            "total_solved": 0
        }
        save_data()
    return data["users"][uid]

def get_level(xp):
    level = 0
    for i, threshold in enumerate(LEVEL_THRESHOLDS):
        if xp >= threshold:
            level = i
        else:
            break
    return min(level, 20)

def get_level_title(level):
    return LEVEL_TITLES.get(min(level, 20), "لا يُهزم 🏛️")

def xp_for_next_level(current_level):
    if current_level >= 20:
        return float('inf')
    return LEVEL_THRESHOLDS[current_level + 1]

def create_progress_bar(current, maximum, length=15):
    if maximum == 0:
        filled = 0
    else:
        filled = int(length * current / maximum)
    bar = "█" * filled + "░" * (length - filled)
    return bar

def track_bot_message(channel_id, message_id):
    cid = str(channel_id)
    if cid not in data.get("bot_messages", {}):
        if "bot_messages" not in data:
            data["bot_messages"] = {}
        data["bot_messages"][cid] = []
    data["bot_messages"][cid].append({"id": message_id, "time": time.time()})
    save_data()

async def run_python_code(code, test_input):
    full_code = code + f"\nprint(solve({repr(test_input)}))"
    try:
        process = await asyncio.create_subprocess_exec(
            sys.executable, "-c", full_code,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        try:
            stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=5.0)
        except asyncio.TimeoutError:
            process.kill()
            return None, "⏰ انتهى الوقت! الكود أخذ أكثر من 5 ثواني"

        if stderr.decode().strip():
            return None, f"❌ خطأ:\n```\n{stderr.decode().strip()}\n```"

        return stdout.decode().strip(), None
    except Exception as e:
        return None, f"❌ خطأ في التشغيل: {str(e)}"


class MainMenuView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)

    @discord.ui.button(label="🏆 التحديات", style=discord.ButtonStyle.primary, row=0)
    async def challenges_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await show_challenges_menu(interaction)

    @discord.ui.button(label="👤 ملفي", style=discord.ButtonStyle.success, row=0)
    async def profile_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await show_profile(interaction, interaction.user)

    @discord.ui.button(label="🏅 المتصدرين", style=discord.ButtonStyle.secondary, row=0)
    async def leaderboard_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await show_leaderboard(interaction)

    @discord.ui.button(label="⚔️ المبارزات", style=discord.ButtonStyle.danger, row=1)
    async def duels_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await show_duels_menu(interaction)

    @discord.ui.button(label="🐉 البوس", style=discord.ButtonStyle.primary, row=1)
    async def boss_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await show_boss_info(interaction)

    @discord.ui.button(label="🏪 المتجر", style=discord.ButtonStyle.success, row=1)
    async def shop_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await show_shop(interaction)

    @discord.ui.button(label="💰 تحويل عملات", style=discord.ButtonStyle.secondary, row=2)
    async def transfer_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await show_transfer_menu(interaction)

    @discord.ui.button(label="📖 المساعدة", style=discord.ButtonStyle.secondary, row=2)
    async def help_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await show_help(interaction)


class ChallengesMenuView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)

    @discord.ui.button(label="🟢 سهل", style=discord.ButtonStyle.success)
    async def easy_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await show_challenge(interaction, "easy")

    @discord.ui.button(label="🟡 متوسط", style=discord.ButtonStyle.primary)
    async def medium_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await show_challenge(interaction, "medium")

    @discord.ui.button(label="🔴 صعب", style=discord.ButtonStyle.danger)
    async def hard_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await show_challenge(interaction, "hard")

    @discord.ui.button(label="📅 تحدي اليوم", style=discord.ButtonStyle.secondary)
    async def daily_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await show_daily_challenge(interaction)

    @discord.ui.button(label="🔙 رجوع", style=discord.ButtonStyle.secondary)
    async def back_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = create_main_embed()
        await interaction.response.edit_message(embed=embed, view=MainMenuView())


class SubmitCodeModal(discord.ui.Modal, title="📝 أرسل حلك"):
    def __init__(self, challenge, difficulty, is_duel=False, duel_data=None, is_boss=False):
        super().__init__()
        self.challenge = challenge
        self.difficulty = difficulty
        self.is_duel = is_duel
        self.duel_data = duel_data
        self.is_boss = is_boss

    code_input = discord.ui.TextInput(
        label="اكتب كود Python هنا",
        style=discord.TextStyle.paragraph,
        placeholder="def solve(s):\n    # اكتب حلك هنا\n    return result",
        required=True,
        max_length=2000
    )

    async def on_submit(self, interaction: discord.Interaction):
        code = self.code_input.value
        user = get_user(interaction.user.id)
        start_time = time.time()
        passed = 0
        total = len(self.challenge["test_cases"])
        results = []
        has_error = False
        error_msg = ""

        for tc in self.challenge["test_cases"]:
            output, err = await run_python_code(code, tc["input"])
            if err:
                has_error = True
                error_msg = err
                results.append(f"❌ Input: `{tc['input']}` → خطأ")
                break
            expected = str(tc["output"]).strip()
            actual = str(output).strip() if output else ""
            if actual == expected:
                passed += 1
                results.append(f"✅ Input: `{tc['input']}` → `{actual}`")
            else:
                results.append(f"❌ Input: `{tc['input']}` → `{actual}` (المتوقع: `{expected}`)")

        exec_time = round((time.time() - start_time) * 1000)

        embed = discord.Embed(color=discord.Color.green() if passed == total else discord.Color.red())
        embed.set_author(name=f"نتيجة {interaction.user.display_name}", icon_url=interaction.user.display_avatar.url)

        if passed == total:
            embed.title = "🎉 أحسنت! كل الاختبارات نجحت"
            embed.description = f"**{self.challenge['title']}**\n\n" + "\n".join(results)

            xp_earned = self.challenge.get("xp", 50)
            coins_earned = xp_earned // 2

            if not self.is_duel and not self.is_boss:
                challenge_id = f"{self.difficulty}_{self.challenge['title']}"
                if challenge_id not in user["solved"]:
                    user["solved"].append(challenge_id)
                    user["total_solved"] = user.get("total_solved", 0) + 1
                else:
                    xp_earned = xp_earned // 3
                    coins_earned = coins_earned // 3
                    embed.add_field(name="ℹ️ ملاحظة", value="حليت هذا التحدي قبل كذا! XP مخفض", inline=False)

                today = datetime.now().strftime("%Y-%m-%d")
                if user.get("last_solve_date") == today:
                    user["streak"] = user.get("streak", 0)
                elif user.get("last_solve_date") == (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d"):
                    user["streak"] = user.get("streak", 0) + 1
                    if user["streak"] >= 3:
                        streak_bonus = min(user["streak"] * 5, 50)
                        xp_earned += streak_bonus
                        embed.add_field(name="🔥 سلسلة انتصارات!", value=f"**{user['streak']} أيام** متتالية! +{streak_bonus} XP إضافي", inline=False)
                else:
                    user["streak"] = 1
                user["last_solve_date"] = today

                old_level = user["level"]
                user["xp"] += xp_earned
                user["coins"] = user.get("coins", 0) + coins_earned
                user["level"] = get_level(user["xp"])

                embed.add_field(name="💫 المكافأة", value=f"+{xp_earned} XP | +{coins_earned} 🪙", inline=True)
                embed.add_field(name="📊 المستوى", value=f"Lv.{user['level']} {get_level_title(user['level'])}", inline=True)

                if user["level"] > old_level:
                    embed.add_field(
                        name="🎊 ترقية!",
                        value=f"وصلت مستوى **{user['level']}** - {get_level_title(user['level'])}",
                        inline=False
                    )

                    new_badges = check_badges(user)
                    if new_badges:
                        embed.add_field(name="🏅 شارات جديدة!", value="\n".join(new_badges), inline=False)

            elif self.is_boss:
                damage = random.randint(30, 80)
                if data.get("boss"):
                    data["boss"]["hp"] = max(0, data["boss"]["hp"] - damage)
                    user["boss_damage"] = user.get("boss_damage", 0) + damage
                    user["xp"] += xp_earned // 2
                    user["coins"] = user.get("coins", 0) + coins_earned // 2
                    user["level"] = get_level(user["xp"])
                    embed.add_field(name="⚔️ ضرر على البوس!", value=f"**-{damage} HP** | البوس باقي: **{data['boss']['hp']} HP**", inline=False)
                    embed.add_field(name="💫 المكافأة", value=f"+{xp_earned//2} XP | +{coins_earned//2} 🪙", inline=True)

                    if data["boss"]["hp"] <= 0:
                        embed.add_field(
                            name="🎊🎊🎊 البوس انهزم! 🎊🎊🎊",
                            value=f"مبروك! البوس **{data['boss']['title']}** انهزم!\nكل المشاركين يحصلون على مكافآت إضافية!",
                            inline=False
                        )
                        boss_reward = data["boss"].get("xp_reward", 200)
                        boss_coins = data["boss"].get("coins_reward", 500)
                        for uid, udata in data["users"].items():
                            if udata.get("boss_damage", 0) > 0:
                                udata["xp"] += boss_reward
                                udata["coins"] = udata.get("coins", 0) + boss_coins
                                udata["level"] = get_level(udata["xp"])
                                udata["boss_damage"] = 0
                        data["boss"] = None

            elif self.is_duel and self.duel_data:
                duel_id = self.duel_data["duel_id"]
                if duel_id in data.get("duels", {}):
                    duel = data["duels"][duel_id]
                    uid = str(interaction.user.id)
                    duel["results"][uid] = {
                        "passed": passed,
                        "total": total,
                        "time": exec_time
                    }
                    if len(duel["results"]) == 2:
                        await resolve_duel(interaction, duel_id)

            embed.add_field(name="⏱️ وقت التنفيذ", value=f"{exec_time}ms", inline=True)

            complexity = analyze_complexity(code)
            if complexity:
                embed.add_field(name="📈 تحليل الكود", value=complexity, inline=False)
        else:
            embed.title = f"❌ {passed}/{total} اختبارات نجحت"
            embed.description = f"**{self.challenge['title']}**\n\n" + "\n".join(results)
            if has_error:
                embed.add_field(name="🐛 تفاصيل الخطأ", value=error_msg[:1024], inline=False)
            embed.add_field(name="⏱️ وقت التنفيذ", value=f"{exec_time}ms", inline=True)
            embed.add_field(name="💡 نصيحة", value="راجع الكود وحاول مرة ثانية!", inline=False)

        save_data()
        msg = await interaction.response.send_message(embed=embed)
        try:
            sent = await interaction.original_response()
            track_bot_message(interaction.channel_id, sent.id)
        except:
            pass


class ChallengeView(discord.ui.View):
    def __init__(self, challenge, difficulty):
        super().__init__(timeout=300)
        self.challenge = challenge
        self.difficulty = difficulty

    @discord.ui.button(label="📝 أرسل حلك", style=discord.ButtonStyle.success, emoji="💻")
    async def submit_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = SubmitCodeModal(self.challenge, self.difficulty)
        await interaction.response.send_modal(modal)

    @discord.ui.button(label="🔄 تحدي ثاني", style=discord.ButtonStyle.primary)
    async def another_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await show_challenge(interaction, self.difficulty)

    @discord.ui.button(label="🔙 رجوع", style=discord.ButtonStyle.secondary)
    async def back_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = discord.Embed(
            title="🏆 اختر مستوى التحدي",
            description="اختر صعوبة التحدي اللي تبيه:",
            color=discord.Color.blue()
        )
        await interaction.response.edit_message(embed=embed, view=ChallengesMenuView())


class BossAttackView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)

    @discord.ui.button(label="⚔️ هاجم البوس!", style=discord.ButtonStyle.danger, emoji="🗡️")
    async def attack_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not data.get("boss"):
            await interaction.response.send_message("❌ ما في بوس حالياً!", ephemeral=True)
            return
        boss = data["boss"]
        challenge = {
            "title": boss["title"],
            "description": boss["description"],
            "test_cases": boss["test_cases"],
            "xp": boss.get("xp_reward", 200)
        }
        modal = SubmitCodeModal(challenge, "boss", is_boss=True)
        await interaction.response.send_modal(modal)

    @discord.ui.button(label="🔙 رجوع", style=discord.ButtonStyle.secondary)
    async def back_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = create_main_embed()
        await interaction.response.edit_message(embed=embed, view=MainMenuView())


class DuelChallengeView(discord.ui.View):
    def __init__(self, challenge, duel_id, challenger_id, opponent_id):
        super().__init__(timeout=300)
        self.challenge = challenge
        self.duel_id = duel_id
        self.challenger_id = challenger_id
        self.opponent_id = opponent_id

    @discord.ui.button(label="📝 أرسل حلك", style=discord.ButtonStyle.success, emoji="⚔️")
    async def submit_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        uid = str(interaction.user.id)
        if uid != str(self.challenger_id) and uid != str(self.opponent_id):
            await interaction.response.send_message("❌ هذا المبارزة مو لك!", ephemeral=True)
            return

        if self.duel_id in data.get("duels", {}) and uid in data["duels"][self.duel_id].get("results", {}):
            await interaction.response.send_message("❌ أنت سلمت حلك بالفعل!", ephemeral=True)
            return

        duel_data = {"duel_id": self.duel_id}
        modal = SubmitCodeModal(self.challenge, "medium", is_duel=True, duel_data=duel_data)
        await interaction.response.send_modal(modal)


class DuelRequestView(discord.ui.View):
    def __init__(self, challenger: discord.User, opponent: discord.User):
        super().__init__(timeout=60)
        self.challenger = challenger
        self.opponent = opponent

    @discord.ui.button(label="✅ أقبل التحدي!", style=discord.ButtonStyle.success)
    async def accept_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.opponent.id:
            await interaction.response.send_message("❌ هذا التحدي مو لك!", ephemeral=True)
            return

        all_challenges = CHALLENGES["easy"] + CHALLENGES["medium"]
        challenge = random.choice(all_challenges)
        duel_id = f"duel_{self.challenger.id}_{self.opponent.id}_{int(time.time())}"

        data.setdefault("duels", {})[duel_id] = {
            "challenger": str(self.challenger.id),
            "opponent": str(self.opponent.id),
            "challenge": challenge["title"],
            "results": {},
            "time": time.time()
        }
        save_data()

        embed = discord.Embed(
            title=f"⚔️ مبارزة: {self.challenger.display_name} ضد {self.opponent.display_name}",
            color=discord.Color.red()
        )
        embed.add_field(name="📋 التحدي", value=f"**{challenge['title']}**", inline=False)
        embed.add_field(name="📝 الوصف", value=challenge["description"], inline=False)
        embed.add_field(name="🧪 مثال", value=f"Input: `{challenge['test_cases'][0]['input']}`\nOutput: `{challenge['test_cases'][0]['output']}`", inline=False)
        embed.add_field(name="⏰ الوقت", value="5 دقائق", inline=True)
        embed.set_footer(text="أسرع واحد يحل صح يكسب! 🏆")

        view = DuelChallengeView(challenge, duel_id, self.challenger.id, self.opponent.id)
        await interaction.response.edit_message(embed=embed, view=view)

    @discord.ui.button(label="❌ أرفض", style=discord.ButtonStyle.danger)
    async def decline_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.opponent.id:
            await interaction.response.send_message("❌ هذا التحدي مو لك!", ephemeral=True)
            return

        embed = discord.Embed(
            title="❌ المبارزة مرفوضة",
            description=f"**{self.opponent.display_name}** رفض تحدي **{self.challenger.display_name}**",
            color=discord.Color.grey()
        )
        await interaction.response.edit_message(embed=embed, view=None)


class ShopView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)

    @discord.ui.button(label="🎨 لقب مخصص - 200🪙", style=discord.ButtonStyle.primary)
    async def title_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = BuyTitleModal()
        await interaction.response.send_modal(modal)

    @discord.ui.button(label="⚡ 2x XP (ساعة) - 300🪙", style=discord.ButtonStyle.success)
    async def boost_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        user = get_user(interaction.user.id)
        if user.get("coins", 0) < 300:
            await interaction.response.send_message("❌ ما عندك عملات كافية!", ephemeral=True)
            return
        user["coins"] -= 300
        user["xp_boost"] = time.time() + 3600
        save_data()
        embed = discord.Embed(
            title="✅ تم الشراء!",
            description="⚡ **2x XP** مفعل لمدة ساعة!",
            color=discord.Color.green()
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @discord.ui.button(label="🛡️ حماية السلسلة - 150🪙", style=discord.ButtonStyle.secondary)
    async def shield_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        user = get_user(interaction.user.id)
        if user.get("coins", 0) < 150:
            await interaction.response.send_message("❌ ما عندك عملات كافية!", ephemeral=True)
            return
        user["coins"] -= 150
        user["streak_shield"] = True
        save_data()
        embed = discord.Embed(
            title="✅ تم الشراء!",
            description="🛡️ **حماية السلسلة** مفعلة! سلسلة انتصاراتك محمية لمرة واحدة",
            color=discord.Color.green()
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @discord.ui.button(label="🔙 رجوع", style=discord.ButtonStyle.secondary)
    async def back_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = create_main_embed()
        await interaction.response.edit_message(embed=embed, view=MainMenuView())


class BuyTitleModal(discord.ui.Modal, title="🎨 اشتري لقب مخصص"):
    title_input = discord.ui.TextInput(
        label="اكتب اللقب اللي تبيه",
        style=discord.TextStyle.short,
        placeholder="مثال: ملك الخوارزميات",
        max_length=30
    )

    async def on_submit(self, interaction: discord.Interaction):
        user = get_user(interaction.user.id)
        if user.get("coins", 0) < 200:
            await interaction.response.send_message("❌ ما عندك عملات كافية! تحتاج 200🪙", ephemeral=True)
            return
        user["coins"] -= 200
        user["custom_title"] = self.title_input.value
        save_data()
        embed = discord.Embed(
            title="✅ تم الشراء!",
            description=f"🎨 لقبك الجديد: **{self.title_input.value}**",
            color=discord.Color.green()
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)


class TransferModal(discord.ui.Modal, title="💰 تحويل عملات"):
    user_input = discord.ui.TextInput(
        label="ID المستخدم أو @mention",
        style=discord.TextStyle.short,
        placeholder="مثال: 123456789 أو اسم المستخدم"
    )
    amount_input = discord.ui.TextInput(
        label="المبلغ",
        style=discord.TextStyle.short,
        placeholder="مثال: 50"
    )

    async def on_submit(self, interaction: discord.Interaction):
        sender = get_user(interaction.user.id)
        try:
            amount = int(self.amount_input.value)
        except ValueError:
            await interaction.response.send_message("❌ المبلغ لازم يكون رقم!", ephemeral=True)
            return

        if amount <= 0:
            await interaction.response.send_message("❌ المبلغ لازم يكون أكبر من صفر!", ephemeral=True)
            return

        if sender.get("coins", 0) < amount:
            await interaction.response.send_message(f"❌ ما عندك عملات كافية! عندك {sender.get('coins', 0)}🪙", ephemeral=True)
            return

        target_text = self.user_input.value.strip()
        target_id = None

        mention_match = re.search(r'(\d{17,20})', target_text)
        if mention_match:
            target_id = int(mention_match.group(1))
        else:
            try:
                target_id = int(target_text)
            except ValueError:
                for member in interaction.guild.members:
                    if member.name.lower() == target_text.lower() or member.display_name.lower() == target_text.lower():
                        target_id = member.id
                        break

        if not target_id:
            await interaction.response.send_message("❌ ما لقيت المستخدم! تأكد من الID أو الاسم", ephemeral=True)
            return

        if target_id == interaction.user.id:
            await interaction.response.send_message("❌ ما تقدر تحول لنفسك!", ephemeral=True)
            return

        receiver = get_user(target_id)
        sender["coins"] -= amount
        receiver["coins"] = receiver.get("coins", 0) + amount
        save_data()

        target_member = interaction.guild.get_member(target_id)
        target_name = target_member.display_name if target_member else f"User#{target_id}"

        embed = discord.Embed(
            title="✅ تم التحويل!",
            description=f"💰 **{interaction.user.display_name}** حوّل **{amount}🪙** لـ **{target_name}**",
            color=discord.Color.green()
        )
        embed.add_field(name="رصيدك المتبقي", value=f"{sender['coins']}🪙", inline=True)
        await interaction.response.send_message(embed=embed)
        try:
            sent = await interaction.original_response()
            track_bot_message(interaction.channel_id, sent.id)
        except:
            pass


def create_main_embed():
    embed = discord.Embed(
        title="🤖 Code Arena",
        description="**ساحة البرمجة التنافسية!**\n\n"
                    "حل تحديات برمجية، نافس أصدقاءك، واصعد في الترتيب!\n\n"
                    "━━━━━━━━━━━━━━━━━━━━━━━",
        color=discord.Color.from_rgb(88, 101, 242)
    )
    embed.add_field(
        name="🏆 التحديات",
        value="حل تحديات سهلة ومتوسطة وصعبة",
        inline=True
    )
    embed.add_field(
        name="⚔️ المبارزات",
        value="تحدى أصدقاءك في مبارزة كود!",
        inline=True
    )
    embed.add_field(
        name="🐉 البوس الأسبوعي",
        value="تعاونوا مع بعض لهزيمة البوس!",
        inline=True
    )
    embed.add_field(
        name="🏅 المتصدرين",
        value="شوف مين الأفضل في السيرفر",
        inline=True
    )
    embed.add_field(
        name="🏪 المتجر",
        value="اشتري ألقاب وبوستات بالعملات",
        inline=True
    )
    embed.add_field(
        name="💰 التحويل",
        value="حوّل عملات لأصدقائك",
        inline=True
    )

    if data.get("boss"):
        boss = data["boss"]
        hp_bar = create_progress_bar(boss["hp"], boss.get("max_hp", 500), 10)
        embed.add_field(
            name=f"🐉 بوس حالي: {boss['title']}",
            value=f"{hp_bar} {boss['hp']}/{boss.get('max_hp', 500)} HP",
            inline=False
        )

    embed.set_footer(text="Code Arena v2.0 | اختر من الأزرار تحت 👇")
    embed.set_thumbnail(url="https://cdn-icons-png.flaticon.com/512/6062/6062646.png")
    return embed

def analyze_complexity(code):
    tips = []
    code_lower = code.lower()

    if code_lower.count("for") >= 2:
        nested = False
        lines = code.split("\n")
        indent_levels = []
        for line in lines:
            if "for " in line:
                indent = len(line) - len(line.lstrip())
                indent_levels.append(indent)
        if len(indent_levels) >= 2:
            for i in range(1, len(indent_levels)):
                if indent_levels[i] > indent_levels[i-1]:
                    nested = True
                    break
        if nested:
            tips.append("⚠️ **التعقيد:** O(n²) - حلقات متداخلة")
            tips.append("💡 **نصيحة:** جرب تستخدم HashMap أو Set")
        else:
            tips.append("📊 **التعقيد:** O(n) - ممتاز!")
    elif "for " in code_lower or "while " in code_lower:
        tips.append("📊 **التعقيد:** O(n) تقريباً")

    if "recursion" in code_lower or (code_lower.count("def ") >= 1 and "solve" in code_lower):
        func_name_match = re.search(r'def (\w+)', code)
        if func_name_match:
            fname = func_name_match.group(1)
            if fname in code.split(f"def {fname}")[1] if f"def {fname}" in code else "":
                tips.append("🔄 **تكرار (Recursion):** تأكد من وجود base case")

    if "+" in code and ("str" in code_lower or "'' " in code or '"" ' in code):
        tips.append("💡 **نصيحة:** استخدم `join()` بدل جمع النصوص بـ +")

    if not tips:
        tips.append("✅ **الكود يبدو نظيف!**")

    return "\n".join(tips)

def check_badges(user):
    new_badges = []
    badges = user.get("badges", [])

    badge_checks = [
        ("🌟 أول حل", "first_solve", user.get("total_solved", 0) >= 1),
        ("⭐ حلال المشاكل", "solver_10", user.get("total_solved", 0) >= 10),
        ("💎 خبير الحلول", "solver_50", user.get("total_solved", 0) >= 50),
        ("🔥 سلسلة 7 أيام", "streak_7", user.get("streak", 0) >= 7),
        ("🌈 سلسلة 30 يوم", "streak_30", user.get("streak", 0) >= 30),
        ("⚔️ مبارز", "duelist", user.get("duels_won", 0) >= 1),
        ("🗡️ محارب", "warrior", user.get("duels_won", 0) >= 10),
        ("🐉 قاتل البوس", "boss_killer", user.get("boss_damage", 0) >= 100),
        ("💰 ثري", "rich", user.get("coins", 0) >= 1000),
        ("👑 مستوى 10", "level_10", user.get("level", 0) >= 10),
        ("🏛️ مستوى 20", "level_20", user.get("level", 0) >= 20),
    ]

    for badge_name, badge_id, condition in badge_checks:
        if condition and badge_id not in badges:
            badges.append(badge_id)
            new_badges.append(badge_name)

    user["badges"] = badges
    return new_badges

async def show_challenges_menu(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🏆 التحديات البرمجية",
        description="اختر مستوى الصعوبة:\n\n"
                    "🟢 **سهل** — تحديات للمبتدئين (+25-30 XP)\n"
                    "🟡 **متوسط** — تحديات تحتاج تفكير (+55-65 XP)\n"
                    "🔴 **صعب** — تحديات للمحترفين (+90-100 XP)\n"
                    "📅 **تحدي اليوم** — تحدي يومي خاص!",
        color=discord.Color.gold()
    )
    user = get_user(interaction.user.id)
    embed.add_field(name="📊 إحصائياتك", value=f"تحديات محلولة: **{user.get('total_solved', 0)}**\nسلسلة: **{user.get('streak', 0)}** 🔥", inline=False)
    await interaction.response.edit_message(embed=embed, view=ChallengesMenuView())

async def show_challenge(interaction: discord.Interaction, difficulty: str):
    challenges = CHALLENGES[difficulty]
    challenge = random.choice(challenges)

    difficulty_map = {"easy": "🟢 سهل", "medium": "🟡 متوسط", "hard": "🔴 صعب"}
    color_map = {"easy": discord.Color.green(), "medium": discord.Color.gold(), "hard": discord.Color.red()}

    embed = discord.Embed(
        title=f"{difficulty_map[difficulty]} | {challenge['title']}",
        description=challenge["description"],
        color=color_map[difficulty]
    )
    embed.add_field(
        name="🧪 أمثلة",
        value="\n".join([f"Input: `{tc['input']}` → Output: `{tc['output']}`" for tc in challenge["test_cases"][:2]]),
        inline=False
    )
    embed.add_field(name="💫 المكافأة", value=f"+{challenge['xp']} XP | +{challenge['xp']//2} 🪙", inline=True)
    embed.add_field(name="🧪 اختبارات", value=f"{len(challenge['test_cases'])} اختبارات", inline=True)
    embed.add_field(
        name="📝 طريقة الحل",
        value="```python\ndef solve(s):\n    # اكتب حلك هنا\n    return result\n```",
        inline=False
    )
    embed.set_footer(text="اضغط 'أرسل حلك' وأكتب الكود في Python 🐍")

    view = ChallengeView(challenge, difficulty)
    await interaction.response.edit_message(embed=embed, view=view)

async def show_daily_challenge(interaction: discord.Interaction):
    today = datetime.now().strftime("%Y-%m-%d")

    if data.get("last_challenge_date") != today or not data.get("daily_challenge"):
        all_challenges = []
        for diff, challs in CHALLENGES.items():
            for c in challs:
                all_challenges.append((diff, c))
        diff, challenge = random.choice(all_challenges)
        data["daily_challenge"] = {"difficulty": diff, "challenge": challenge}
        data["last_challenge_date"] = today
        save_data()

    dc = data["daily_challenge"]
    challenge = dc["challenge"]
    difficulty = dc["difficulty"]

    difficulty_map = {"easy": "🟢 سهل", "medium": "🟡 متوسط", "hard": "🔴 صعب"}
    color_map = {"easy": discord.Color.green(), "medium": discord.Color.gold(), "hard": discord.Color.red()}

    embed = discord.Embed(
        title=f"📅 تحدي اليوم | {difficulty_map[difficulty]}",
        description=f"**{challenge['title']}**\n\n{challenge['description']}",
        color=color_map[difficulty]
    )
    embed.add_field(
        name="🧪 أمثلة",
        value="\n".join([f"Input: `{tc['input']}` → Output: `{tc['output']}`" for tc in challenge["test_cases"][:2]]),
        inline=False
    )
    bonus_xp = int(challenge["xp"] * 1.5)
    embed.add_field(name="💫 مكافأة مضاعفة!", value=f"+{bonus_xp} XP | +{bonus_xp//2} 🪙", inline=True)
    embed.add_field(name="📅 التاريخ", value=today, inline=True)
    embed.set_footer(text="تحدي اليوم بيتغير كل يوم الساعة 12! 🕛")

    daily_challenge = challenge.copy()
    daily_challenge["xp"] = bonus_xp
    view = ChallengeView(daily_challenge, difficulty)
    await interaction.response.edit_message(embed=embed, view=view)

async def show_profile(interaction: discord.Interaction, target_user: discord.User):
    user = get_user(target_user.id)
    level = user["level"]
    xp = user["xp"]
    next_lvl_xp = xp_for_next_level(level)
    prev_lvl_xp = LEVEL_THRESHOLDS[level] if level < len(LEVEL_THRESHOLDS) else 0

    if next_lvl_xp == float('inf'):
        progress_bar = create_progress_bar(1, 1)
        progress_text = "MAX LEVEL! 🏆"
    else:
        current_progress = xp - prev_lvl_xp
        needed = next_lvl_xp - prev_lvl_xp
        progress_bar = create_progress_bar(current_progress, needed)
        progress_text = f"{current_progress}/{needed} XP"

    embed = discord.Embed(
        title=f"👤 ملف {target_user.display_name}",
        color=discord.Color.from_rgb(88, 101, 242)
    )
    embed.set_thumbnail(url=target_user.display_avatar.url)

    custom_title = user.get("custom_title", "")
    title_text = f'"{custom_title}"\n' if custom_title else ""

    embed.description = (
        f"{title_text}"
        f"**المستوى {level}** — {get_level_title(level)}\n"
        f"{progress_bar}\n"
        f"{progress_text}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━"
    )

    embed.add_field(name="💫 XP", value=f"**{xp}**", inline=True)
    embed.add_field(name="🪙 عملات", value=f"**{user.get('coins', 0)}**", inline=True)
    embed.add_field(name="🔥 سلسلة", value=f"**{user.get('streak', 0)}** أيام", inline=True)
    embed.add_field(name="✅ تحديات محلولة", value=f"**{user.get('total_solved', 0)}**", inline=True)
    embed.add_field(name="⚔️ مبارزات فاز", value=f"**{user.get('duels_won', 0)}**", inline=True)
    embed.add_field(name="💔 مبارزات خسر", value=f"**{user.get('duels_lost', 0)}**", inline=True)

    badges = user.get("badges", [])
    badge_map = {
        "first_solve": "🌟", "solver_10": "⭐", "solver_50": "💎",
        "streak_7": "🔥", "streak_30": "🌈", "duelist": "⚔️",
        "warrior": "🗡️", "boss_killer": "🐉", "rich": "💰",
        "level_10": "👑", "level_20": "🏛️"
    }
    if badges:
        badge_display = " ".join([badge_map.get(b, "🏅") for b in badges])
        embed.add_field(name="🏅 الشارات", value=badge_display, inline=False)
    else:
        embed.add_field(name="🏅 الشارات", value="ما عندك شارات بعد. حل تحديات لتكسب!", inline=False)

    if user.get("xp_boost") and user["xp_boost"] > time.time():
        remaining = int(user["xp_boost"] - time.time())
        embed.add_field(name="⚡ بوست نشط", value=f"2x XP — باقي {remaining//60} دقيقة", inline=False)

    view = discord.ui.View(timeout=300)
    back_btn = discord.ui.Button(label="🔙 رجوع", style=discord.ButtonStyle.secondary)
    async def back_callback(inter):
        embed = create_main_embed()
        await inter.response.edit_message(embed=embed, view=MainMenuView())
    back_btn.callback = back_callback
    view.add_item(back_btn)

    await interaction.response.edit_message(embed=embed, view=view)

async def show_leaderboard(interaction: discord.Interaction):
    if not data["users"]:
        embed = discord.Embed(
            title="🏅 لوحة المتصدرين",
            description="ما في لاعبين بعد! كن أول واحد يحل تحدي!",
            color=discord.Color.gold()
        )
        await interaction.response.edit_message(embed=embed, view=MainMenuView())
        return

    sorted_users = sorted(data["users"].items(), key=lambda x: x[1].get("xp", 0), reverse=True)

    embed = discord.Embed(
        title="🏅 لوحة المتصدرين — أفضل المبرمجين",
        color=discord.Color.gold()
    )

    medals = ["🥇", "🥈", "🥉"]
    leaderboard_text = ""

    for i, (uid, udata) in enumerate(sorted_users[:15]):
        try:
            member = interaction.guild.get_member(int(uid))
            name = member.display_name if member else f"User#{uid[:6]}"
        except:
            name = f"User#{uid[:6]}"

        medal = medals[i] if i < 3 else f"**{i+1}.**"
        level = udata.get("level", 0)
        xp = udata.get("xp", 0)
        title = get_level_title(level)

        leaderboard_text += f"{medal} **{name}** — {xp} XP (Lv.{level} {title})\n"

    embed.description = leaderboard_text

    user_rank = None
    uid = str(interaction.user.id)
    for i, (u, _) in enumerate(sorted_users):
        if u == uid:
            user_rank = i + 1
            break

    if user_rank:
        user = get_user(interaction.user.id)
        embed.add_field(
            name="📊 ترتيبك",
            value=f"**#{user_rank}** — {user['xp']} XP (Lv.{user['level']})",
            inline=False
        )

    embed.set_footer(text=f"إجمالي المبرمجين: {len(sorted_users)}")

    view = discord.ui.View(timeout=300)
    back_btn = discord.ui.Button(label="🔙 رجوع", style=discord.ButtonStyle.secondary)
    async def back_callback(inter):
        embed = create_main_embed()
        await inter.response.edit_message(embed=embed, view=MainMenuView())
    back_btn.callback = back_callback
    view.add_item(back_btn)

    await interaction.response.edit_message(embed=embed, view=view)

async def show_duels_menu(interaction: discord.Interaction):
    user = get_user(interaction.user.id)
    embed = discord.Embed(
        title="⚔️ المبارزات",
        description="تحدى أي عضو في السيرفر في مبارزة كود!\n\n"
                    "**كيف تشتغل:**\n"
                    "1️⃣ استخدم الأمر `/duel @اسم` لتحدي شخص\n"
                    "2️⃣ الشخص يقبل أو يرفض\n"
                    "3️⃣ البوت يعطيكم تحدي\n"
                    "4️⃣ أسرع واحد يحل صح يكسب!\n\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"🏆 انتصاراتك: **{user.get('duels_won', 0)}**\n"
                    f"💔 هزائمك: **{user.get('duels_lost', 0)}**",
        color=discord.Color.red()
    )

    total = user.get('duels_won', 0) + user.get('duels_lost', 0)
    if total > 0:
        winrate = round(user.get('duels_won', 0) / total * 100)
        embed.add_field(name="📊 نسبة الفوز", value=f"**{winrate}%**", inline=True)

    embed.set_footer(text="استخدم /duel @اسم لبدء مبارزة!")

    view = discord.ui.View(timeout=300)
    back_btn = discord.ui.Button(label="🔙 رجوع", style=discord.ButtonStyle.secondary)
    async def back_callback(inter):
        embed = create_main_embed()
        await inter.response.edit_message(embed=embed, view=MainMenuView())
    back_btn.callback = back_callback
    view.add_item(back_btn)

    await interaction.response.edit_message(embed=embed, view=view)

async def show_boss_info(interaction: discord.Interaction):
    if not data.get("boss"):
        spawn_boss()

    boss = data.get("boss")
    if not boss:
        embed = discord.Embed(
            title="🐉 البوس الأسبوعي",
            description="ما في بوس حالياً! انتظر البوس الجديد...",
            color=discord.Color.dark_grey()
        )
        view = discord.ui.View(timeout=300)
        back_btn = discord.ui.Button(label="🔙 رجوع", style=discord.ButtonStyle.secondary)
        async def back_callback(inter):
            e = create_main_embed()
            await inter.response.edit_message(embed=e, view=MainMenuView())
        back_btn.callback = back_callback
        view.add_item(back_btn)
        await interaction.response.edit_message(embed=embed, view=view)
        return

    hp_bar = create_progress_bar(boss["hp"], boss.get("max_hp", 500), 20)

    embed = discord.Embed(
        title=f"🐉 بوس أسبوعي: {boss['title']}",
        description=f"**{boss['description']}**\n\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"❤️ **HP:** {boss['hp']}/{boss.get('max_hp', 500)}\n"
                    f"{hp_bar}\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━━",
        color=discord.Color.dark_red()
    )

    embed.add_field(name="🎁 مكافأة الفوز", value=f"+{boss.get('xp_reward', 200)} XP | +{boss.get('coins_reward', 500)} 🪙", inline=False)

    top_damage = sorted(
        [(uid, udata.get("boss_damage", 0)) for uid, udata in data["users"].items() if udata.get("boss_damage", 0) > 0],
        key=lambda x: x[1], reverse=True
    )[:5]

    if top_damage:
        damage_text = ""
        for i, (uid, dmg) in enumerate(top_damage):
            try:
                member = interaction.guild.get_member(int(uid))
                name = member.display_name if member else f"User#{uid[:6]}"
            except:
                name = f"User#{uid[:6]}"
            damage_text += f"**{i+1}.** {name} — {dmg} ضرر\n"
        embed.add_field(name="⚔️ أكثر ضرر", value=damage_text, inline=False)

    embed.add_field(
        name="📝 كيف تهاجم؟",
        value="حل التحدي بشكل صحيح عشان تسوي ضرر للبوس!\nكل حل صح = 30-80 ضرر عشوائي",
        inline=False
    )

    embed.set_footer(text="تعاونوا مع بعض عشان تهزمونه! 💪")

    await interaction.response.edit_message(embed=embed, view=BossAttackView())

async def show_shop(interaction: discord.Interaction):
    user = get_user(interaction.user.id)
    embed = discord.Embed(
        title="🏪 المتجر",
        description=f"رصيدك: **{user.get('coins', 0)}** 🪙\n\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━━\n\n"
                    f"🎨 **لقب مخصص** — 200🪙\n"
                    f"اختر لقب يظهر في ملفك\n\n"
                    f"⚡ **2x XP (ساعة)** — 300🪙\n"
                    f"كل XP تكسبه يتضاعف لمدة ساعة\n\n"
                    f"🛡️ **حماية السلسلة** — 150🪙\n"
                    f"تحمي سلسلة انتصاراتك من الانقطاع",
        color=discord.Color.purple()
    )
    await interaction.response.edit_message(embed=embed, view=ShopView())

async def show_transfer_menu(interaction: discord.Interaction):
    modal = TransferModal()
    await interaction.response.send_modal(modal)

async def show_help(interaction: discord.Interaction):
    embed = discord.Embed(
        title="📖 دليل Code Arena",
        description="مرحباً بك في ساحة البرمجة! هنا كل شي تحتاج تعرفه:",
        color=discord.Color.blue()
    )
    embed.add_field(
        name="🎮 الأوامر الأساسية",
        value=(
            "`/code` — القائمة الرئيسية\n"
            "`/help` — هذه الصفحة\n"
            "`/duel @اسم` — تحدي شخص\n"
            "`/pay @اسم المبلغ` — تحويل عملات\n"
            "`/profile [@اسم]` — عرض الملف الشخصي\n"
            "`/leaderboard` — لوحة المتصدرين"
        ),
        inline=False
    )
    embed.add_field(
        name="🏆 نظام المستويات",
        value=(
            "حل التحديات واكسب XP!\n"
            "🟢 سهل: 25-30 XP\n"
            "🟡 متوسط: 55-65 XP\n"
            "🔴 صعب: 90-100 XP\n"
            "📅 تحدي اليوم: 1.5x XP!"
        ),
        inline=True
    )
    embed.add_field(
        name="💰 العملات",
        value=(
            "تكسب عملات مع كل حل\n"
            "استخدمها في المتجر\n"
            "أو حولها لأصدقائك"
        ),
        inline=True
    )
    embed.add_field(
        name="🔥 سلسلة الانتصارات",
        value="حل تحدي كل يوم متتالي\nعشان تكسب XP إضافي!\n3+ أيام = بونص!",
        inline=True
    )
    embed.add_field(
        name="⚔️ المبارزات",
        value="تحدى أصدقائك!\nأسرع واحد يحل صح يكسب\n+100 XP للفائز",
        inline=True
    )
    embed.add_field(
        name="🐉 البوس الأسبوعي",
        value="تعاونوا لهزيمة البوس!\nكل حل صح = ضرر عشوائي\nالكل يكسب مكافآت!",
        inline=True
    )
    embed.add_field(
        name="🏅 الشارات",
        value="أكمل إنجازات واكسب شارات:\n🌟 أول حل | ⭐ 10 حلول | 🔥 7 أيام متتالية\n⚔️ فوز في مبارزة | 🐉 ضرر للبوس",
        inline=False
    )
    embed.set_footer(text="استمتع بالبرمجة والمنافسة! 🚀")

    view = discord.ui.View(timeout=300)
    back_btn = discord.ui.Button(label="🔙 رجوع", style=discord.ButtonStyle.secondary)
    async def back_callback(inter):
        e = create_main_embed()
        await inter.response.edit_message(embed=e, view=MainMenuView())
    back_btn.callback = back_callback
    view.add_item(back_btn)

    await interaction.response.edit_message(embed=embed, view=view)

async def resolve_duel(interaction: discord.Interaction, duel_id: str):
    duel = data["duels"][duel_id]
    results = duel["results"]

    challenger_id = duel["challenger"]
    opponent_id = duel["opponent"]

    c_result = results.get(challenger_id, {})
    o_result = results.get(opponent_id, {})

    c_passed = c_result.get("passed", 0)
    o_passed = o_result.get("passed", 0)
    c_time = c_result.get("time", 99999)
    o_time = o_result.get("time", 99999)

    winner_id = None
    loser_id = None

    if c_passed > o_passed:
        winner_id = challenger_id
        loser_id = opponent_id
    elif o_passed > c_passed:
        winner_id = opponent_id
        loser_id = challenger_id
    elif c_time < o_time:
        winner_id = challenger_id
        loser_id = opponent_id
    elif o_time < c_time:
        winner_id = opponent_id
        loser_id = challenger_id

    if winner_id:
        winner = get_user(int(winner_id))
        loser = get_user(int(loser_id))
        winner["duels_won"] = winner.get("duels_won", 0) + 1
        loser["duels_lost"] = loser.get("duels_lost", 0) + 1
        winner["xp"] += 100
        winner["coins"] = winner.get("coins", 0) + 75
        winner["level"] = get_level(winner["xp"])
        loser["xp"] += 25
        loser["level"] = get_level(loser["xp"])

        try:
            winner_member = interaction.guild.get_member(int(winner_id))
            loser_member = interaction.guild.get_member(int(loser_id))
            winner_name = winner_member.display_name if winner_member else "???"
            loser_name = loser_member.display_name if loser_member else "???"
        except:
            winner_name = "???"
            loser_name = "???"

        embed = discord.Embed(
            title="⚔️ نتيجة المبارزة!",
            description=f"🏆 **{winner_name}** فاز على **{loser_name}**!",
            color=discord.Color.gold()
        )
        embed.add_field(name=f"👤 {winner_name}", value=f"✅ {c_passed if winner_id == challenger_id else o_passed} نجح | ⏱️ {c_time if winner_id == challenger_id else o_time}ms", inline=True)
        embed.add_field(name=f"👤 {loser_name}", value=f"❌ {c_passed if loser_id == challenger_id else o_passed} نجح | ⏱️ {c_time if loser_id == challenger_id else o_time}ms", inline=True)
        embed.add_field(name="🎁 المكافآت", value=f"🏆 الفائز: +100 XP | +75 🪙\n💔 الخاسر: +25 XP", inline=False)
    else:
        embed = discord.Embed(
            title="⚔️ تعادل!",
            description="كلاكم حليتوا بنفس المستوى والسرعة! 🤝",
            color=discord.Color.blue()
        )
        for uid in [challenger_id, opponent_id]:
            u = get_user(int(uid))
            u["xp"] += 50
            u["level"] = get_level(u["xp"])

    save_data()
    del data["duels"][duel_id]
    save_data()

    await interaction.channel.send(embed=embed)

def spawn_boss():
    boss_template = random.choice(BOSS_CHALLENGES)
    data["boss"] = {
        "title": boss_template["title"],
        "description": boss_template["description"],
        "test_cases": boss_template["test_cases"],
        "hp": boss_template["hp"],
        "max_hp": boss_template["hp"],
        "xp_reward": boss_template["xp_reward"],
        "coins_reward": boss_template["coins_reward"],
        "spawned": time.time()
    }
    for uid in data["users"]:
        data["users"][uid]["boss_damage"] = 0
    save_data()


@bot.event
async def on_ready():
    print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"  🤖 Code Arena Bot")
    print(f"  ✅ {bot.user} متصل!")
    print(f"  📡 السيرفرات: {len(bot.guilds)}")
    print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

    try:
        synced = await bot.tree.sync()
        print(f"  🔄 تم مزامنة {len(synced)} أمر")
    except Exception as e:
        print(f"  ❌ خطأ في المزامنة: {e}")

    if not data.get("boss"):
        spawn_boss()

    cleanup_messages.start()
    boss_respawn.start()
    daily_challenge_reset.start()


@tasks.loop(minutes=5)
async def cleanup_messages():
    now = time.time()
    five_minutes = 300

    for channel_id, messages in list(data.get("bot_messages", {}).items()):
        old_messages = [m for m in messages if now - m["time"] > five_minutes]

        for msg_data in old_messages:
            try:
                channel = bot.get_channel(int(channel_id))
                if channel:
                    try:
                        msg = await channel.fetch_message(msg_data["id"])
                        await msg.delete()
                    except (discord.NotFound, discord.Forbidden):
                        pass
            except:
                pass

        data["bot_messages"][channel_id] = [m for m in messages if now - m["time"] <= five_minutes]

    save_data()


@tasks.loop(hours=1)
async def boss_respawn():
    if not data.get("boss"):
        spawn_boss()
    elif data["boss"].get("spawned"):
        if time.time() - data["boss"]["spawned"] > 604800:
            spawn_boss()


@tasks.loop(hours=1)
async def daily_challenge_reset():
    today = datetime.now().strftime("%Y-%m-%d")
    if data.get("last_challenge_date") != today:
        data["daily_challenge"] = None
        save_data()


@bot.tree.command(name="code", description="🤖 افتح قائمة Code Arena الرئيسية")
async def code_command(interaction: discord.Interaction):
    get_user(interaction.user.id)
    embed = create_main_embed()
    await interaction.response.send_message(embed=embed, view=MainMenuView())
    try:
        sent = await interaction.original_response()
        track_bot_message(interaction.channel_id, sent.id)
    except:
        pass


@bot.tree.command(name="help", description="📖 عرض دليل المساعدة")
async def help_command(interaction: discord.Interaction):
    embed = discord.Embed(
        title="📖 دليل Code Arena",
        description="مرحباً بك في ساحة البرمجة!",
        color=discord.Color.blue()
    )
    embed.add_field(
        name="🎮 الأوامر",
        value=(
            "`/code` — القائمة الرئيسية\n"
            "`/help` — المساعدة\n"
            "`/duel @اسم` — مبارزة\n"
            "`/pay @اسم المبلغ` — تحويل عملات\n"
            "`/profile [@اسم]` — الملف الشخصي\n"
            "`/leaderboard` — المتصدرين"
        ),
        inline=False
    )
    embed.add_field(
        name="📝 كيف تحل؟",
        value="1. اختر تحدي من `/code`\n2. اكتب دالة `solve()` بالبايثون\n3. البوت يختبر كودك تلقائياً!",
        inline=False
    )
    await interaction.response.send_message(embed=embed)
    try:
        sent = await interaction.original_response()
        track_bot_message(interaction.channel_id, sent.id)
    except:
        pass


@bot.tree.command(name="duel", description="⚔️ تحدي عضو في مبارزة كود")
@app_commands.describe(opponent="العضو اللي تبي تتحداه")
async def duel_command(interaction: discord.Interaction, opponent: discord.User):
    if opponent.id == interaction.user.id:
        await interaction.response.send_message("❌ ما تقدر تتحدى نفسك! 😅", ephemeral=True)
        return

    if opponent.bot:
        await interaction.response.send_message("❌ ما تقدر تتحدى بوت!", ephemeral=True)
        return

    embed = discord.Embed(
        title="⚔️ طلب مبارزة!",
        description=f"**{interaction.user.display_name}** يتحدى **{opponent.display_name}** في مبارزة كود!\n\n"
                    f"🏆 الفائز يكسب: +100 XP | +75 🪙\n"
                    f"⏰ عندك دقيقة تقبل أو ترفض!",
        color=discord.Color.red()
    )
    embed.set_thumbnail(url="https://cdn-icons-png.flaticon.com/512/2936/2936886.png")

    view = DuelRequestView(interaction.user, opponent)
    await interaction.response.send_message(content=f"{opponent.mention}", embed=embed, view=view)
    try:
        sent = await interaction.original_response()
        track_bot_message(interaction.channel_id, sent.id)
    except:
        pass


@bot.tree.command(name="pay", description="💰 تحويل عملات لعضو ثاني")
@app_commands.describe(user="العضو اللي تبي تحوله", amount="المبلغ")
async def pay_command(interaction: discord.Interaction, user: discord.User, amount: int):
    if user.id == interaction.user.id:
        await interaction.response.send_message("❌ ما تقدر تحول لنفسك!", ephemeral=True)
        return

    if amount <= 0:
        await interaction.response.send_message("❌ المبلغ لازم يكون أكبر من صفر!", ephemeral=True)
        return

    sender = get_user(interaction.user.id)
    if sender.get("coins", 0) < amount:
        await interaction.response.send_message(f"❌ ما عندك عملات كافية! عندك {sender.get('coins', 0)}🪙", ephemeral=True)
        return

    receiver = get_user(user.id)
    sender["coins"] -= amount
    receiver["coins"] = receiver.get("coins", 0) + amount
    save_data()

    embed = discord.Embed(
        title="✅ تم التحويل!",
        description=f"💰 **{interaction.user.display_name}** حوّل **{amount}🪙** لـ **{user.display_name}**",
        color=discord.Color.green()
    )
    embed.add_field(name="💳 رصيدك", value=f"{sender['coins']}🪙", inline=True)
    await interaction.response.send_message(embed=embed)
    try:
        sent = await interaction.original_response()
        track_bot_message(interaction.channel_id, sent.id)
    except:
        pass


@bot.tree.command(name="profile", description="👤 عرض الملف الشخصي")
@app_commands.describe(user="العضو (اختياري)")
async def profile_command(interaction: discord.Interaction, user: Optional[discord.User] = None):
    target = user or interaction.user
    target_user = get_user(target.id)
    level = target_user["level"]
    xp = target_user["xp"]
    next_lvl_xp = xp_for_next_level(level)
    prev_lvl_xp = LEVEL_THRESHOLDS[level] if level < len(LEVEL_THRESHOLDS) else 0

    if next_lvl_xp == float('inf'):
        progress_bar = create_progress_bar(1, 1)
        progress_text = "MAX LEVEL! 🏆"
    else:
        current_progress = xp - prev_lvl_xp
        needed = next_lvl_xp - prev_lvl_xp
        progress_bar = create_progress_bar(current_progress, needed)
        progress_text = f"{current_progress}/{needed} XP"

    embed = discord.Embed(
        title=f"👤 ملف {target.display_name}",
        color=discord.Color.from_rgb(88, 101, 242)
    )
    embed.set_thumbnail(url=target.display_avatar.url)

    custom_title = target_user.get("custom_title", "")
    title_text = f'"{custom_title}"\n' if custom_title else ""

    embed.description = (
        f"{title_text}"
        f"**المستوى {level}** — {get_level_title(level)}\n"
        f"{progress_bar}\n{progress_text}"
    )
    embed.add_field(name="💫 XP", value=f"**{xp}**", inline=True)
    embed.add_field(name="🪙 عملات", value=f"**{target_user.get('coins', 0)}**", inline=True)
    embed.add_field(name="🔥 سلسلة", value=f"**{target_user.get('streak', 0)}**", inline=True)
    embed.add_field(name="✅ محلول", value=f"**{target_user.get('total_solved', 0)}**", inline=True)
    embed.add_field(name="⚔️ فوز", value=f"**{target_user.get('duels_won', 0)}**", inline=True)
    embed.add_field(name="💔 خسارة", value=f"**{target_user.get('duels_lost', 0)}**", inline=True)

    badges = target_user.get("badges", [])
    badge_map = {
        "first_solve": "🌟", "solver_10": "⭐", "solver_50": "💎",
        "streak_7": "🔥", "streak_30": "🌈", "duelist": "⚔️",
        "warrior": "🗡️", "boss_killer": "🐉", "rich": "💰",
        "level_10": "👑", "level_20": "🏛️"
    }
    if badges:
        embed.add_field(name="🏅 شارات", value=" ".join([badge_map.get(b, "🏅") for b in badges]), inline=False)

    await interaction.response.send_message(embed=embed)
    try:
        sent = await interaction.original_response()
        track_bot_message(interaction.channel_id, sent.id)
    except:
        pass


@bot.tree.command(name="leaderboard", description="🏅 عرض لوحة المتصدرين")
async def leaderboard_command(interaction: discord.Interaction):
    if not data["users"]:
        embed = discord.Embed(title="🏅 المتصدرين", description="ما في لاعبين بعد!", color=discord.Color.gold())
        await interaction.response.send_message(embed=embed)
        return

    sorted_users = sorted(data["users"].items(), key=lambda x: x[1].get("xp", 0), reverse=True)
    medals = ["🥇", "🥈", "🥉"]
    text = ""

    for i, (uid, udata) in enumerate(sorted_users[:10]):
        try:
            member = interaction.guild.get_member(int(uid))
            name = member.display_name if member else f"User#{uid[:6]}"
        except:
            name = f"User#{uid[:6]}"
        medal = medals[i] if i < 3 else f"**{i+1}.**"
        text += f"{medal} **{name}** — {udata.get('xp', 0)} XP (Lv.{udata.get('level', 0)})\n"

    embed = discord.Embed(title="🏅 لوحة المتصدرين", description=text, color=discord.Color.gold())
    embed.set_footer(text=f"إجمالي: {len(sorted_users)} مبرمج")
    await interaction.response.send_message(embed=embed)
    try:
        sent = await interaction.original_response()
        track_bot_message(interaction.channel_id, sent.id)
    except:
        pass


@bot.event
async def on_message(message):
    if message.author.bot:
        return
    await bot.process_commands(message)


TOKEN = os.environ.get("DISCORD_TOKEN") or os.environ.get("TOKEN")
if not TOKEN:
    print("❌ ما لقيت TOKEN! حط DISCORD_TOKEN في Environment Variables")
    exit(1)

bot.run(TOKEN)