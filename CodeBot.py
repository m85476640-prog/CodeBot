import discord
from discord import app_commands
from discord.ext import commands, tasks
import asyncio
import json
import os
import random
import time
import sys
import re
from datetime import datetime, timedelta
from typing import Optional
import subprocess
import tempfile

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)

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
    "python": {
        "easy": [
            {
                "title": "عكس النص",
                "description": "اكتب كود يستقبل نص من المستخدم ويطبعه معكوس بدون استخدام reverse أو [::-1]",
                "template": "s = input()\n# اكتب حلك هنا",
                "test_cases": [
                    {"input": "hello", "output": "olleh"},
                    {"input": "world", "output": "dlrow"},
                    {"input": "abc", "output": "cba"},
                    {"input": "a", "output": "a"}
                ],
                "xp": 30
            },
            {
                "title": "عد الحروف المتحركة",
                "description": "اكتب كود يستقبل نص من المستخدم ويطبع عدد الحروف المتحركة (a,e,i,o,u) كبيرة وصغيرة",
                "template": "s = input()\n# اكتب حلك هنا",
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
                "description": "اكتب كود يستقبل رقم من المستخدم ويطبع مجموع أرقامه",
                "template": "n = input()\n# اكتب حلك هنا",
                "test_cases": [
                    {"input": "123", "output": "6"},
                    {"input": "999", "output": "27"},
                    {"input": "0", "output": "0"},
                    {"input": "10", "output": "1"}
                ],
                "xp": 30
            },
            {
                "title": "تحويل الحرارة",
                "description": "اكتب كود يستقبل درجة حرارة بالسيلسيوس ويطبعها بالفهرنهايت (F = C * 9/5 + 32) كرقم صحيح",
                "template": "c = float(input())\n# اكتب حلك هنا",
                "test_cases": [
                    {"input": "0", "output": "32"},
                    {"input": "100", "output": "212"},
                    {"input": "37", "output": "98"},
                    {"input": "-40", "output": "-40"}
                ],
                "xp": 25
            },
            {
                "title": "عد الكلمات",
                "description": "اكتب كود يستقبل جملة ويطبع عدد الكلمات فيها",
                "template": "s = input()\n# اكتب حلك هنا",
                "test_cases": [
                    {"input": "hello world", "output": "2"},
                    {"input": "I love programming", "output": "3"},
                    {"input": "one", "output": "1"},
                    {"input": "a b c d e", "output": "5"}
                ],
                "xp": 25
            },
            {
                "title": "أكبر من رقمين",
                "description": "اكتب كود يستقبل رقمين مفصولين بمسافة ويطبع الأكبر",
                "template": "a, b = map(int, input().split())\n# اكتب حلك هنا",
                "test_cases": [
                    {"input": "5 3", "output": "5"},
                    {"input": "10 20", "output": "20"},
                    {"input": "7 7", "output": "7"},
                    {"input": "-1 -5", "output": "-1"}
                ],
                "xp": 20
            },
            {
                "title": "هل الرقم سالب؟",
                "description": "اكتب كود يستقبل رقم ويطبع positive لو موجب و negative لو سالب و zero لو صفر",
                "template": "n = int(input())\n# اكتب حلك هنا",
                "test_cases": [
                    {"input": "5", "output": "positive"},
                    {"input": "-3", "output": "negative"},
                    {"input": "0", "output": "zero"},
                    {"input": "100", "output": "positive"}
                ],
                "xp": 20
            },
            {
                "title": "مضاعفات الرقم",
                "description": "اكتب كود يستقبل رقم n ويطبع أول 5 مضاعفات له مفصولة بمسافة",
                "template": "n = int(input())\n# اكتب حلك هنا",
                "test_cases": [
                    {"input": "3", "output": "3 6 9 12 15"},
                    {"input": "5", "output": "5 10 15 20 25"},
                    {"input": "1", "output": "1 2 3 4 5"},
                    {"input": "7", "output": "7 14 21 28 35"}
                ],
                "xp": 25
            }
        ],
        "medium": [
            {
                "title": "FizzBuzz",
                "description": "اكتب كود يستقبل رقم n ويطبع من 1 لـ n مفصولة بفاصلة: الرقم يقبل القسمة على 3 اكتب Fizz، على 5 اكتب Buzz، على 3 و 5 اكتب FizzBuzz، غير كذا الرقم نفسه",
                "template": "n = int(input())\n# اكتب حلك هنا",
                "test_cases": [
                    {"input": "5", "output": "1,2,Fizz,4,Buzz"},
                    {"input": "15", "output": "1,2,Fizz,4,Buzz,Fizz,7,8,Fizz,Buzz,11,Fizz,13,14,FizzBuzz"},
                    {"input": "3", "output": "1,2,Fizz"}
                ],
                "xp": 60
            },
            {
                "title": "Palindrome تحقق",
                "description": "اكتب كود يستقبل نص ويطبع true لو النص palindrome و false لو لا. تجاهل المسافات والحروف الكبيرة",
                "template": "s = input()\n# اكتب حلك هنا",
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
                "description": "اكتب كود يستقبل نص ويضغطه: الحروف المتكررة المتتالية تُكتب مرة مع عددها. لو مرة واحدة لا تكتب رقم",
                "template": "s = input()\n# اكتب حلك هنا",
                "test_cases": [
                    {"input": "aabcccccaaa", "output": "a2bc5a3"},
                    {"input": "abc", "output": "abc"},
                    {"input": "aabb", "output": "a2b2"},
                    {"input": "aaaa", "output": "a4"}
                ],
                "xp": 65
            },
            {
                "title": "فيبوناتشي",
                "description": "اكتب كود يستقبل رقم n ويطبع أول n أرقام من سلسلة فيبوناتشي مفصولة بفاصلة",
                "template": "n = int(input())\n# اكتب حلك هنا",
                "test_cases": [
                    {"input": "5", "output": "0,1,1,2,3"},
                    {"input": "8", "output": "0,1,1,2,3,5,8,13"},
                    {"input": "1", "output": "0"},
                    {"input": "2", "output": "0,1"}
                ],
                "xp": 55
            },
            {
                "title": "مصفوفة الضرب",
                "description": "اكتب كود يستقبل رقم n ويطبع جدول الضرب لـ n من 1 لـ 10 بالشكل n*i=result كل واحد في سطر",
                "template": "n = int(input())\n# اكتب حلك هنا",
                "test_cases": [
                    {"input": "2", "output": "2*1=2\n2*2=4\n2*3=6\n2*4=8\n2*5=10\n2*6=12\n2*7=14\n2*8=16\n2*9=18\n2*10=20"},
                    {"input": "5", "output": "5*1=5\n5*2=10\n5*3=15\n5*4=20\n5*5=25\n5*6=30\n5*7=35\n5*8=40\n5*9=45\n5*10=50"}
                ],
                "xp": 55
            },
            {
                "title": "إزالة التكرار",
                "description": "اكتب كود يستقبل أرقام مفصولة بفاصلة ويطبعها بدون تكرار بنفس الترتيب مفصولة بفاصلة",
                "template": "s = input()\n# اكتب حلك هنا",
                "test_cases": [
                    {"input": "1,2,3,2,1,4", "output": "1,2,3,4"},
                    {"input": "5,5,5", "output": "5"},
                    {"input": "1,2,3", "output": "1,2,3"},
                    {"input": "3,1,3,1,2", "output": "3,1,2"}
                ],
                "xp": 55
            }
        ],
        "hard": [
            {
                "title": "أطول سلسلة بدون تكرار",
                "description": "اكتب كود يستقبل نص ويطبع طول أطول سلسلة فرعية متتالية بدون حروف مكررة",
                "template": "s = input()\n# اكتب حلك هنا",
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
                "description": "اكتب كود يستقبل نص فيه أقواس (){}[] ويطبع true لو متوازنة و false لو لا",
                "template": "s = input()\n# اكتب حلك هنا",
                "test_cases": [
                    {"input": "()[]{}", "output": "true"},
                    {"input": "(]", "output": "false"},
                    {"input": "([{}])", "output": "true"},
                    {"input": "{[}]", "output": "false"},
                    {"input": "", "output": "true"}
                ],
                "xp": 100
            },
            {
                "title": "أرقام رومانية",
                "description": "اكتب كود يستقبل رقم روماني ويطبع قيمته العددية",
                "template": "s = input()\n# اكتب حلك هنا",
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
                "description": "اكتب كود يستقبل رقم n ويطبع جميع الأعداد الأولية من 2 إلى n مفصولة بفاصلة",
                "template": "n = int(input())\n# اكتب حلك هنا",
                "test_cases": [
                    {"input": "10", "output": "2,3,5,7"},
                    {"input": "20", "output": "2,3,5,7,11,13,17,19"},
                    {"input": "2", "output": "2"},
                    {"input": "1", "output": ""}
                ],
                "xp": 90
            },
            {
                "title": "تحويل للنظام الثنائي",
                "description": "اكتب كود يستقبل رقم عشري ويطبعه بالنظام الثنائي بدون استخدام bin()",
                "template": "n = int(input())\n# اكتب حلك هنا",
                "test_cases": [
                    {"input": "10", "output": "1010"},
                    {"input": "0", "output": "0"},
                    {"input": "255", "output": "11111111"},
                    {"input": "1", "output": "1"},
                    {"input": "7", "output": "111"}
                ],
                "xp": 90
            }
        ]
    },
    "cpp": {
        "easy": [
            {
                "title": "عكس النص",
                "description": "اكتب برنامج C++ يستقبل نص ويطبعه معكوس بدون استخدام reverse",
                "template": '#include <iostream>\n#include <string>\nusing namespace std;\nint main() {\n    string s;\n    cin >> s;\n    // اكتب حلك هنا\n    return 0;\n}',
                "test_cases": [
                    {"input": "hello", "output": "olleh"},
                    {"input": "world", "output": "dlrow"},
                    {"input": "abc", "output": "cba"},
                    {"input": "a", "output": "a"}
                ],
                "xp": 35
            },
            {
                "title": "عد الحروف المتحركة",
                "description": "اكتب برنامج C++ يستقبل نص ويطبع عدد الحروف المتحركة (a,e,i,o,u) كبيرة وصغيرة",
                "template": '#include <iostream>\n#include <string>\nusing namespace std;\nint main() {\n    string s;\n    cin >> s;\n    // اكتب حلك هنا\n    return 0;\n}',
                "test_cases": [
                    {"input": "hello", "output": "2"},
                    {"input": "AEIOU", "output": "5"},
                    {"input": "xyz", "output": "0"},
                    {"input": "Beautiful", "output": "5"}
                ],
                "xp": 35
            },
            {
                "title": "مجموع الأرقام",
                "description": "اكتب برنامج C++ يستقبل رقم ويطبع مجموع أرقامه",
                "template": '#include <iostream>\nusing namespace std;\nint main() {\n    int n;\n    cin >> n;\n    // اكتب حلك هنا\n    return 0;\n}',
                "test_cases": [
                    {"input": "123", "output": "6"},
                    {"input": "999", "output": "27"},
                    {"input": "0", "output": "0"},
                    {"input": "10", "output": "1"}
                ],
                "xp": 35
            },
            {
                "title": "أكبر من رقمين",
                "description": "اكتب برنامج C++ يستقبل رقمين ويطبع الأكبر",
                "template": '#include <iostream>\nusing namespace std;\nint main() {\n    int a, b;\n    cin >> a >> b;\n    // اكتب حلك هنا\n    return 0;\n}',
                "test_cases": [
                    {"input": "5 3", "output": "5"},
                    {"input": "10 20", "output": "20"},
                    {"input": "7 7", "output": "7"},
                    {"input": "-1 -5", "output": "-1"}
                ],
                "xp": 25
            },
            {
                "title": "مضاعفات الرقم",
                "description": "اكتب برنامج C++ يستقبل رقم n ويطبع أول 5 مضاعفات له مفصولة بمسافة",
                "template": '#include <iostream>\nusing namespace std;\nint main() {\n    int n;\n    cin >> n;\n    // اكتب حلك هنا\n    return 0;\n}',
                "test_cases": [
                    {"input": "3", "output": "3 6 9 12 15"},
                    {"input": "5", "output": "5 10 15 20 25"},
                    {"input": "1", "output": "1 2 3 4 5"},
                    {"input": "7", "output": "7 14 21 28 35"}
                ],
                "xp": 30
            },
            {
                "title": "تحويل الحرارة",
                "description": "اكتب برنامج C++ يستقبل درجة حرارة بالسيلسيوس ويطبعها بالفهرنهايت كرقم صحيح",
                "template": '#include <iostream>\nusing namespace std;\nint main() {\n    int c;\n    cin >> c;\n    // اكتب حلك هنا\n    return 0;\n}',
                "test_cases": [
                    {"input": "0", "output": "32"},
                    {"input": "100", "output": "212"},
                    {"input": "37", "output": "98"},
                    {"input": "-40", "output": "-40"}
                ],
                "xp": 25
            }
        ],
        "medium": [
            {
                "title": "FizzBuzz",
                "description": "اكتب برنامج C++ يستقبل رقم n ويطبع من 1 لـ n مفصولة بفاصلة: يقبل القسمة على 3 اكتب Fizz، على 5 اكتب Buzz، على 3 و 5 اكتب FizzBuzz",
                "template": '#include <iostream>\nusing namespace std;\nint main() {\n    int n;\n    cin >> n;\n    // اكتب حلك هنا\n    return 0;\n}',
                "test_cases": [
                    {"input": "5", "output": "1,2,Fizz,4,Buzz"},
                    {"input": "15", "output": "1,2,Fizz,4,Buzz,Fizz,7,8,Fizz,Buzz,11,Fizz,13,14,FizzBuzz"},
                    {"input": "3", "output": "1,2,Fizz"}
                ],
                "xp": 65
            },
            {
                "title": "فيبوناتشي",
                "description": "اكتب برنامج C++ يستقبل رقم n ويطبع أول n أرقام فيبوناتشي مفصولة بفاصلة",
                "template": '#include <iostream>\nusing namespace std;\nint main() {\n    int n;\n    cin >> n;\n    // اكتب حلك هنا\n    return 0;\n}',
                "test_cases": [
                    {"input": "5", "output": "0,1,1,2,3"},
                    {"input": "8", "output": "0,1,1,2,3,5,8,13"},
                    {"input": "1", "output": "0"},
                    {"input": "2", "output": "0,1"}
                ],
                "xp": 60
            },
            {
                "title": "عكس رقم",
                "description": "اكتب برنامج C++ يستقبل رقم صحيح ويطبعه معكوس",
                "template": '#include <iostream>\nusing namespace std;\nint main() {\n    int n;\n    cin >> n;\n    // اكتب حلك هنا\n    return 0;\n}',
                "test_cases": [
                    {"input": "123", "output": "321"},
                    {"input": "1000", "output": "1"},
                    {"input": "5", "output": "5"},
                    {"input": "9876", "output": "6789"}
                ],
                "xp": 55
            },
            {
                "title": "ترتيب Bubble Sort",
                "description": "اكتب برنامج C++ يستقبل أرقام مفصولة بفاصلة ويطبعها مرتبة تصاعدياً بـ Bubble Sort",
                "template": '#include <iostream>\n#include <string>\n#include <vector>\n#include <sstream>\nusing namespace std;\nint main() {\n    string s;\n    getline(cin, s);\n    // اكتب حلك هنا\n    return 0;\n}',
                "test_cases": [
                    {"input": "5,3,1,4,2", "output": "1,2,3,4,5"},
                    {"input": "9,1,5", "output": "1,5,9"},
                    {"input": "1", "output": "1"},
                    {"input": "3,3,1", "output": "1,3,3"}
                ],
                "xp": 65
            }
        ],
        "hard": [
            {
                "title": "الأقواس المتوازنة",
                "description": "اكتب برنامج C++ يستقبل نص فيه أقواس (){}[] ويطبع true لو متوازنة و false لو لا",
                "template": '#include <iostream>\n#include <string>\n#include <stack>\nusing namespace std;\nint main() {\n    string s;\n    getline(cin, s);\n    // اكتب حلك هنا\n    return 0;\n}',
                "test_cases": [
                    {"input": "()[]{}", "output": "true"},
                    {"input": "(]", "output": "false"},
                    {"input": "([{}])", "output": "true"},
                    {"input": "{[}]", "output": "false"},
                    {"input": "", "output": "true"}
                ],
                "xp": 110
            },
            {
                "title": "أعداد أولية",
                "description": "اكتب برنامج C++ يستقبل رقم n ويطبع الأعداد الأولية من 2 إلى n مفصولة بفاصلة",
                "template": '#include <iostream>\nusing namespace std;\nint main() {\n    int n;\n    cin >> n;\n    // اكتب حلك هنا\n    return 0;\n}',
                "test_cases": [
                    {"input": "10", "output": "2,3,5,7"},
                    {"input": "20", "output": "2,3,5,7,11,13,17,19"},
                    {"input": "2", "output": "2"},
                    {"input": "1", "output": ""}
                ],
                "xp": 100
            },
            {
                "title": "تحويل للنظام الثنائي",
                "description": "اكتب برنامج C++ يستقبل رقم عشري ويطبعه بالنظام الثنائي بدون دوال جاهزة",
                "template": '#include <iostream>\n#include <string>\nusing namespace std;\nint main() {\n    int n;\n    cin >> n;\n    // اكتب حلك هنا\n    return 0;\n}',
                "test_cases": [
                    {"input": "10", "output": "1010"},
                    {"input": "0", "output": "0"},
                    {"input": "255", "output": "11111111"},
                    {"input": "1", "output": "1"},
                    {"input": "7", "output": "111"}
                ],
                "xp": 95
            },
            {
                "title": "أرقام رومانية",
                "description": "اكتب برنامج C++ يستقبل رقم روماني ويطبع قيمته العددية",
                "template": '#include <iostream>\n#include <string>\n#include <map>\nusing namespace std;\nint main() {\n    string s;\n    cin >> s;\n    // اكتب حلك هنا\n    return 0;\n}',
                "test_cases": [
                    {"input": "III", "output": "3"},
                    {"input": "IV", "output": "4"},
                    {"input": "IX", "output": "9"},
                    {"input": "XLII", "output": "42"},
                    {"input": "MCMXCIV", "output": "1994"}
                ],
                "xp": 105
            }
        ]
    },
    "csharp": {
        "easy": [
            {
                "title": "عكس النص",
                "description": "اكتب برنامج C# يستقبل نص ويطبعه معكوس بدون Array.Reverse",
                "template": 'using System;\nclass Program {\n    static void Main() {\n        string s = Console.ReadLine();\n        // اكتب حلك هنا\n    }\n}',
                "test_cases": [
                    {"input": "hello", "output": "olleh"},
                    {"input": "world", "output": "dlrow"},
                    {"input": "abc", "output": "cba"},
                    {"input": "a", "output": "a"}
                ],
                "xp": 35
            },
            {
                "title": "عد الحروف المتحركة",
                "description": "اكتب برنامج C# يستقبل نص ويطبع عدد الحروف المتحركة",
                "template": 'using System;\nclass Program {\n    static void Main() {\n        string s = Console.ReadLine();\n        // اكتب حلك هنا\n    }\n}',
                "test_cases": [
                    {"input": "hello", "output": "2"},
                    {"input": "AEIOU", "output": "5"},
                    {"input": "xyz", "output": "0"},
                    {"input": "Beautiful", "output": "5"}
                ],
                "xp": 35
            },
            {
                "title": "مجموع الأرقام",
                "description": "اكتب برنامج C# يستقبل رقم ويطبع مجموع أرقامه",
                "template": 'using System;\nclass Program {\n    static void Main() {\n        string n = Console.ReadLine();\n        // اكتب حلك هنا\n    }\n}',
                "test_cases": [
                    {"input": "123", "output": "6"},
                    {"input": "999", "output": "27"},
                    {"input": "0", "output": "0"},
                    {"input": "10", "output": "1"}
                ],
                "xp": 35
            },
            {
                "title": "أكبر من رقمين",
                "description": "اكتب برنامج C# يستقبل رقمين مفصولين بمسافة ويطبع الأكبر",
                "template": 'using System;\nclass Program {\n    static void Main() {\n        string[] parts = Console.ReadLine().Split();\n        int a = int.Parse(parts[0]);\n        int b = int.Parse(parts[1]);\n        // اكتب حلك هنا\n    }\n}',
                "test_cases": [
                    {"input": "5 3", "output": "5"},
                    {"input": "10 20", "output": "20"},
                    {"input": "7 7", "output": "7"},
                    {"input": "-1 -5", "output": "-1"}
                ],
                "xp": 25
            },
            {
                "title": "مضاعفات الرقم",
                "description": "اكتب برنامج C# يستقبل رقم n ويطبع أول 5 مضاعفات مفصولة بمسافة",
                "template": 'using System;\nclass Program {\n    static void Main() {\n        int n = int.Parse(Console.ReadLine());\n        // اكتب حلك هنا\n    }\n}',
                "test_cases": [
                    {"input": "3", "output": "3 6 9 12 15"},
                    {"input": "5", "output": "5 10 15 20 25"},
                    {"input": "1", "output": "1 2 3 4 5"},
                    {"input": "7", "output": "7 14 21 28 35"}
                ],
                "xp": 30
            },
            {
                "title": "تحويل الحرارة",
                "description": "اكتب برنامج C# يستقبل درجة سيلسيوس ويطبعها فهرنهايت كرقم صحيح",
                "template": 'using System;\nclass Program {\n    static void Main() {\n        int c = int.Parse(Console.ReadLine());\n        // اكتب حلك هنا\n    }\n}',
                "test_cases": [
                    {"input": "0", "output": "32"},
                    {"input": "100", "output": "212"},
                    {"input": "37", "output": "98"},
                    {"input": "-40", "output": "-40"}
                ],
                "xp": 25
            }
        ],
        "medium": [
            {
                "title": "FizzBuzz",
                "description": "اكتب برنامج C# يستقبل رقم n ويطبع FizzBuzz من 1 لـ n مفصولة بفاصلة",
                "template": 'using System;\nclass Program {\n    static void Main() {\n        int n = int.Parse(Console.ReadLine());\n        // اكتب حلك هنا\n    }\n}',
                "test_cases": [
                    {"input": "5", "output": "1,2,Fizz,4,Buzz"},
                    {"input": "15", "output": "1,2,Fizz,4,Buzz,Fizz,7,8,Fizz,Buzz,11,Fizz,13,14,FizzBuzz"},
                    {"input": "3", "output": "1,2,Fizz"}
                ],
                "xp": 65
            },
            {
                "title": "فيبوناتشي",
                "description": "اكتب برنامج C# يستقبل رقم n ويطبع أول n أرقام فيبوناتشي مفصولة بفاصلة",
                "template": 'using System;\nclass Program {\n    static void Main() {\n        int n = int.Parse(Console.ReadLine());\n        // اكتب حلك هنا\n    }\n}',
                "test_cases": [
                    {"input": "5", "output": "0,1,1,2,3"},
                    {"input": "8", "output": "0,1,1,2,3,5,8,13"},
                    {"input": "1", "output": "0"},
                    {"input": "2", "output": "0,1"}
                ],
                "xp": 60
            },
            {
                "title": "عكس رقم",
                "description": "اكتب برنامج C# يستقبل رقم صحيح ويطبعه معكوس",
                "template": 'using System;\nclass Program {\n    static void Main() {\n        int n = int.Parse(Console.ReadLine());\n        // اكتب حلك هنا\n    }\n}',
                "test_cases": [
                    {"input": "123", "output": "321"},
                    {"input": "1000", "output": "1"},
                    {"input": "5", "output": "5"},
                    {"input": "9876", "output": "6789"}
                ],
                "xp": 55
            },
            {
                "title": "إزالة التكرار",
                "description": "اكتب برنامج C# يستقبل أرقام مفصولة بفاصلة ويطبعها بدون تكرار بنفس الترتيب",
                "template": 'using System;\nusing System.Collections.Generic;\nclass Program {\n    static void Main() {\n        string s = Console.ReadLine();\n        // اكتب حلك هنا\n    }\n}',
                "test_cases": [
                    {"input": "1,2,3,2,1,4", "output": "1,2,3,4"},
                    {"input": "5,5,5", "output": "5"},
                    {"input": "1,2,3", "output": "1,2,3"},
                    {"input": "3,1,3,1,2", "output": "3,1,2"}
                ],
                "xp": 60
            }
        ],
        "hard": [
            {
                "title": "الأقواس المتوازنة",
                "description": "اكتب برنامج C# يستقبل نص فيه أقواس (){}[] ويطبع true لو متوازنة و false لو لا",
                "template": 'using System;\nusing System.Collections.Generic;\nclass Program {\n    static void Main() {\n        string s = Console.ReadLine();\n        // اكتب حلك هنا\n    }\n}',
                "test_cases": [
                    {"input": "()[]{}", "output": "true"},
                    {"input": "(]", "output": "false"},
                    {"input": "([{}])", "output": "true"},
                    {"input": "{[}]", "output": "false"},
                    {"input": "", "output": "true"}
                ],
                "xp": 110
            },
            {
                "title": "أعداد أولية",
                "description": "اكتب برنامج C# يستقبل رقم n ويطبع الأعداد الأولية من 2 إلى n مفصولة بفاصلة",
                "template": 'using System;\nclass Program {\n    static void Main() {\n        int n = int.Parse(Console.ReadLine());\n        // اكتب حلك هنا\n    }\n}',
                "test_cases": [
                    {"input": "10", "output": "2,3,5,7"},
                    {"input": "20", "output": "2,3,5,7,11,13,17,19"},
                    {"input": "2", "output": "2"},
                    {"input": "1", "output": ""}
                ],
                "xp": 100
            },
            {
                "title": "أرقام رومانية",
                "description": "اكتب برنامج C# يستقبل رقم روماني ويطبع قيمته العددية",
                "template": 'using System;\nusing System.Collections.Generic;\nclass Program {\n    static void Main() {\n        string s = Console.ReadLine();\n        // اكتب حلك هنا\n    }\n}',
                "test_cases": [
                    {"input": "III", "output": "3"},
                    {"input": "IV", "output": "4"},
                    {"input": "IX", "output": "9"},
                    {"input": "XLII", "output": "42"},
                    {"input": "MCMXCIV", "output": "1994"}
                ],
                "xp": 105
            },
            {
                "title": "تحويل للنظام الثنائي",
                "description": "اكتب برنامج C# يستقبل رقم عشري ويطبعه بالنظام الثنائي بدون Convert.ToString",
                "template": 'using System;\nclass Program {\n    static void Main() {\n        int n = int.Parse(Console.ReadLine());\n        // اكتب حلك هنا\n    }\n}',
                "test_cases": [
                    {"input": "10", "output": "1010"},
                    {"input": "0", "output": "0"},
                    {"input": "255", "output": "11111111"},
                    {"input": "1", "output": "1"},
                    {"input": "7", "output": "111"}
                ],
                "xp": 95
            }
        ]
    }
}

BOSS_CHALLENGES = {
    "python": [
        {
            "title": "🐉 التنين الخوارزمي",
            "description": "اكتب كود يستقبل أرقام مفصولة بفاصلة ويطبع طول أطول سلسلة فرعية متزايدة",
            "template": "s = input()\n# اكتب حلك هنا",
            "test_cases": [
                {"input": "10,9,2,5,3,7,101,18", "output": "4"},
                {"input": "0,1,0,3,2,3", "output": "4"},
                {"input": "7,7,7,7", "output": "1"},
                {"input": "1,2,3,4,5", "output": "5"}
            ],
            "hp": 500, "xp_reward": 200, "coins_reward": 500
        }
    ],
    "cpp": [
        {
            "title": "🐉 التنين الخوارزمي",
            "description": "اكتب برنامج C++ يستقبل أرقام مفصولة بفاصلة ويطبع طول أطول سلسلة فرعية متزايدة",
            "template": '#include <iostream>\n#include <string>\n#include <vector>\n#include <sstream>\nusing namespace std;\nint main() {\n    string s;\n    getline(cin, s);\n    // اكتب حلك هنا\n    return 0;\n}',
            "test_cases": [
                {"input": "10,9,2,5,3,7,101,18", "output": "4"},
                {"input": "0,1,0,3,2,3", "output": "4"},
                {"input": "7,7,7,7", "output": "1"},
                {"input": "1,2,3,4,5", "output": "5"}
            ],
            "hp": 500, "xp_reward": 200, "coins_reward": 500
        }
    ],
    "csharp": [
        {
            "title": "🐉 التنين الخوارزمي",
            "description": "اكتب برنامج C# يستقبل أرقام مفصولة بفاصلة ويطبع طول أطول سلسلة فرعية متزايدة",
            "template": 'using System;\nusing System.Linq;\nclass Program {\n    static void Main() {\n        string s = Console.ReadLine();\n        // اكتب حلك هنا\n    }\n}',
            "test_cases": [
                {"input": "10,9,2,5,3,7,101,18", "output": "4"},
                {"input": "0,1,0,3,2,3", "output": "4"},
                {"input": "7,7,7,7", "output": "1"},
                {"input": "1,2,3,4,5", "output": "5"}
            ],
            "hp": 500, "xp_reward": 200, "coins_reward": 500
        }
    ]
}

LEVEL_THRESHOLDS = [0, 50, 120, 220, 350, 520, 740, 1010, 1340, 1740, 2200, 2750, 3400, 4150, 5000, 6000, 7200, 8600, 10200, 12000, 14000]

LEVEL_TITLES = {
    0: "مبتدئ 🌱", 1: "متعلم 📚", 2: "مبرمج مبتدئ 💻", 3: "مبرمج 🖥️",
    4: "مبرمج متوسط ⚡", 5: "مطور 🔧", 6: "مطور متقدم 🛠️", 7: "خبير 🎯",
    8: "خبير متقدم 🏅", 9: "محترف 🥇", 10: "محترف متقدم 💎", 11: "ماستر 👑",
    12: "ماستر متقدم 🌟", 13: "أسطورة ⭐", 14: "أسطورة متقدم 🔥",
    15: "إله البرمجة 🏆", 16: "إله متقدم 💫", 17: "خارق 🌈",
    18: "خارق متقدم ✨", 19: "الأعلى 🎆", 20: "لا يُهزم 🏛️"
}

LANG_NAMES = {"python": "🐍 Python", "cpp": "⚙️ C++", "csharp": "🟣 C#"}

def get_user(user_id):
    uid = str(user_id)
    if uid not in data["users"]:
        data["users"][uid] = {
            "xp": 0, "level": 0, "coins": 100, "solved": [], "streak": 0,
            "last_solve_date": None, "duels_won": 0, "duels_lost": 0,
            "boss_damage": 0, "badges": [], "total_solved": 0, "lang": "python",
            "custom_title": ""
        }
        save_data()
    user = data["users"][uid]
    if "lang" not in user:
        user["lang"] = "python"
        save_data()
    return user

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
    if maximum == 0 or maximum == float('inf'):
        filled = length
    else:
        filled = int(length * current / maximum)
    return "█" * filled + "░" * (length - filled)

def track_bot_message(channel_id, message_id):
    cid = str(channel_id)
    if "bot_messages" not in data:
        data["bot_messages"] = {}
    if cid not in data["bot_messages"]:
        data["bot_messages"][cid] = []
    data["bot_messages"][cid].append({"id": message_id, "time": time.time()})
    save_data()

def get_user_lang(user_id):
    user = get_user(user_id)
    return user.get("lang", "python")

async def run_code(code, test_input, lang):
    if lang == "python":
        return await run_python_code(code, test_input)
    elif lang == "cpp":
        return await run_cpp_code(code, test_input)
    elif lang == "csharp":
        return await run_csharp_code(code, test_input)
    return None, "❌ لغة غير مدعومة"

async def run_python_code(code, test_input):
    try:
        process = await asyncio.create_subprocess_exec(
            sys.executable, "-c", code,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        try:
            stdout, stderr = await asyncio.wait_for(
                process.communicate(input=test_input.encode()),
                timeout=5.0
            )
        except asyncio.TimeoutError:
            process.kill()
            return None, "⏰ انتهى الوقت! الكود أخذ أكثر من 5 ثواني"
        if stderr.decode().strip():
            err_text = stderr.decode().strip()
            if "Error" in err_text or "Traceback" in err_text:
                return None, f"❌ خطأ:\n```\n{err_text[-500:]}\n```"
        return stdout.decode().strip(), None
    except Exception as e:
        return None, f"❌ خطأ في التشغيل: {str(e)}"

async def run_cpp_code(code, test_input):
    try:
        with tempfile.NamedTemporaryFile(suffix=".cpp", mode="w", delete=False, encoding="utf-8") as f:
            f.write(code)
            src_path = f.name
        exe_path = src_path.replace(".cpp", "")
        compile_proc = await asyncio.create_subprocess_exec(
            "g++", "-o", exe_path, src_path, "-std=c++17",
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )
        try:
            _, compile_err = await asyncio.wait_for(compile_proc.communicate(), timeout=10.0)
        except asyncio.TimeoutError:
            compile_proc.kill()
            return None, "⏰ انتهى وقت الكمبايل!"
        if compile_proc.returncode != 0:
            return None, f"❌ خطأ كمبايل:\n```\n{compile_err.decode()[-500:]}\n```"
        run_proc = await asyncio.create_subprocess_exec(
            exe_path,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        try:
            stdout, stderr = await asyncio.wait_for(
                run_proc.communicate(input=test_input.encode()),
                timeout=5.0
            )
        except asyncio.TimeoutError:
            run_proc.kill()
            return None, "⏰ انتهى الوقت!"
        try:
            os.remove(src_path)
            os.remove(exe_path)
        except:
            pass
        if run_proc.returncode != 0 and stderr.decode().strip():
            return None, f"❌ خطأ:\n```\n{stderr.decode()[-500:]}\n```"
        return stdout.decode().strip(), None
    except FileNotFoundError:
        return None, "❌ g++ غير مثبت على السيرفر! تواصل مع الإدارة"
    except Exception as e:
        return None, f"❌ خطأ: {str(e)}"

async def run_csharp_code(code, test_input):
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            cs_path = os.path.join(tmpdir, "Program.cs")
            csproj_path = os.path.join(tmpdir, "proj.csproj")
            with open(cs_path, "w", encoding="utf-8") as f:
                f.write(code)
            with open(csproj_path, "w") as f:
                f.write('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net8.0</TargetFramework></PropertyGroup></Project>')
            run_proc = await asyncio.create_subprocess_exec(
                "dotnet", "run", "--project", tmpdir,
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            try:
                stdout, stderr = await asyncio.wait_for(
                    run_proc.communicate(input=test_input.encode()),
                    timeout=15.0
                )
            except asyncio.TimeoutError:
                run_proc.kill()
                return None, "⏰ انتهى الوقت!"
            if run_proc.returncode != 0:
                return None, f"❌ خطأ:\n```\n{stderr.decode()[-500:]}\n```"
            return stdout.decode().strip(), None
    except FileNotFoundError:
        return None, "❌ dotnet غير مثبت على السيرفر! تواصل مع الإدارة"
    except Exception as e:
        return None, f"❌ خطأ: {str(e)}"

def analyze_complexity(code):
    tips = []
    code_lower = code.lower()
    loop_keywords = ["for ", "while ", "foreach "]
    loop_count = sum(code_lower.count(k) for k in loop_keywords)
    if loop_count >= 2:
        lines = code.split("\n")
        indent_levels = []
        for line in lines:
            for kw in loop_keywords:
                if kw in line.lower():
                    indent = len(line) - len(line.lstrip())
                    indent_levels.append(indent)
        nested = False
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
    elif loop_count >= 1:
        tips.append("📊 **التعقيد:** O(n) تقريباً")
    if not tips:
        tips.append("✅ **الكود يبدو نظيف!**")
    return "\n".join(tips)

def check_badges(user):
    new_badges = []
    badges = user.get("badges", [])
    checks = [
        ("🌟 أول حل", "first_solve", user.get("total_solved", 0) >= 1),
        ("⭐ 10 حلول", "solver_10", user.get("total_solved", 0) >= 10),
        ("💎 50 حل", "solver_50", user.get("total_solved", 0) >= 50),
        ("🔥 سلسلة 7 أيام", "streak_7", user.get("streak", 0) >= 7),
        ("🌈 سلسلة 30 يوم", "streak_30", user.get("streak", 0) >= 30),
        ("⚔️ مبارز", "duelist", user.get("duels_won", 0) >= 1),
        ("🗡️ محارب", "warrior", user.get("duels_won", 0) >= 10),
        ("🐉 قاتل البوس", "boss_killer", user.get("boss_damage", 0) >= 100),
        ("💰 ثري", "rich", user.get("coins", 0) >= 1000),
        ("👑 مستوى 10", "level_10", user.get("level", 0) >= 10),
        ("🏛️ مستوى 20", "level_20", user.get("level", 0) >= 20),
    ]
    for badge_name, badge_id, condition in checks:
        if condition and badge_id not in badges:
            badges.append(badge_id)
            new_badges.append(badge_name)
    user["badges"] = badges
    return new_badges

def spawn_boss():
    lang_keys = list(BOSS_CHALLENGES.keys())
    chosen_lang = random.choice(lang_keys)
    boss_template = random.choice(BOSS_CHALLENGES[chosen_lang])
    data["boss"] = {
        "title": boss_template["title"],
        "description": boss_template["description"],
        "template": boss_template["template"],
        "test_cases": boss_template["test_cases"],
        "hp": boss_template["hp"],
        "max_hp": boss_template["hp"],
        "xp_reward": boss_template["xp_reward"],
        "coins_reward": boss_template["coins_reward"],
        "lang": chosen_lang,
        "spawned": time.time()
    }
    for uid in data["users"]:
        data["users"][uid]["boss_damage"] = 0
    save_data()


def create_main_embed(user_id=None):
    embed = discord.Embed(
        title="🤖 Code Arena",
        description=(
            "**ساحة البرمجة التنافسية!**\n\n"
            "حل تحديات برمجية، نافس أصدقاءك، واصعد في الترتيب!\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━━"
        ),
        color=discord.Color.from_rgb(88, 101, 242)
    )
    if user_id:
        user = get_user(user_id)
        lang = user.get("lang", "python")
        embed.add_field(name="🌐 لغتك الحالية", value=f"**{LANG_NAMES.get(lang, lang)}**", inline=False)
    embed.add_field(name="🏆 التحديات", value="حل تحديات بـ 3 مستويات", inline=True)
    embed.add_field(name="⚔️ المبارزات", value="تحدى أصدقاءك!", inline=True)
    embed.add_field(name="🐉 البوس الأسبوعي", value="تعاونوا لهزيمة البوس!", inline=True)
    embed.add_field(name="🏅 المتصدرين", value="شوف مين الأفضل", inline=True)
    embed.add_field(name="🏪 المتجر", value="اشتري ألقاب وبوستات", inline=True)
    embed.add_field(name="💰 التحويل", value="حوّل عملات لأصدقائك", inline=True)
    if data.get("boss") and data["boss"].get("hp", 0) > 0:
        boss = data["boss"]
        hp_bar = create_progress_bar(boss["hp"], boss.get("max_hp", 500), 10)
        embed.add_field(
            name=f"🐉 بوس: {boss['title']} ({LANG_NAMES.get(boss.get('lang', 'python'), '')})",
            value=f"{hp_bar} {boss['hp']}/{boss.get('max_hp', 500)} HP",
            inline=False
        )
    embed.set_footer(text="Code Arena v3.0 | اختر من الأزرار 👇")
    return embed


class SubmitCodeModal(discord.ui.Modal, title="📝 أرسل حلك"):
    def __init__(self, challenge, difficulty, lang, is_duel=False, duel_data=None, is_boss=False):
        super().__init__()
        self.challenge = challenge
        self.difficulty = difficulty
        self.lang = lang
        self.is_duel = is_duel
        self.duel_data = duel_data
        self.is_boss = is_boss
        self.code_input.default = challenge.get("template", "")
        lang_labels = {"python": "كود Python", "cpp": "كود C++", "csharp": "كود C#"}
        self.code_input.label = lang_labels.get(lang, "اكتب الكود هنا")

    code_input = discord.ui.TextInput(
        label="اكتب الكود هنا",
        style=discord.TextStyle.paragraph,
        placeholder="اكتب حلك الكامل هنا...",
        required=True,
        max_length=3000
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
            output, err = await run_code(code, tc["input"], self.lang)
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
            embed.description = f"**{self.challenge['title']}** ({LANG_NAMES.get(self.lang, '')})\n\n" + "\n".join(results)

            xp_earned = self.challenge.get("xp", 50)
            coins_earned = xp_earned // 2

            if user.get("xp_boost") and user["xp_boost"] > time.time():
                xp_earned *= 2
                embed.add_field(name="⚡ بوست نشط!", value="2x XP مفعل!", inline=False)

            if not self.is_duel and not self.is_boss:
                challenge_id = f"{self.lang}_{self.difficulty}_{self.challenge['title']}"
                if challenge_id in user["solved"]:
                    embed.title = "⚠️ حليت هذا التحدي قبل كذا!"
                    embed.description = f"**{self.challenge['title']}**\n\nما تقدر تكسب XP من نفس التحدي مرتين!\nجرب تحدي ثاني 💪"
                    embed.color = discord.Color.orange()
                    embed.add_field(name="⏱️ وقت التنفيذ", value=f"{exec_time}ms", inline=True)
                    save_data()
                    await interaction.response.send_message(embed=embed, ephemeral=True)
                    return

                user["solved"].append(challenge_id)
                user["total_solved"] = user.get("total_solved", 0) + 1

                today = datetime.now().strftime("%Y-%m-%d")
                if user.get("last_solve_date") == (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d"):
                    user["streak"] = user.get("streak", 0) + 1
                    if user["streak"] >= 3:
                        streak_bonus = min(user["streak"] * 5, 50)
                        xp_earned += streak_bonus
                        embed.add_field(name="🔥 سلسلة!", value=f"**{user['streak']} أيام**! +{streak_bonus} XP", inline=False)
                elif user.get("last_solve_date") != today:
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
                        value=f"مستوى **{user['level']}** — {get_level_title(user['level'])}",
                        inline=False
                    )

                new_badges = check_badges(user)
                if new_badges:
                    embed.add_field(name="🏅 شارات جديدة!", value="\n".join(new_badges), inline=False)

            elif self.is_boss:
                damage = random.randint(30, 80)
                if data.get("boss") and data["boss"].get("hp", 0) > 0:
                    data["boss"]["hp"] = max(0, data["boss"]["hp"] - damage)
                    user["boss_damage"] = user.get("boss_damage", 0) + damage
                    user["xp"] += xp_earned // 2
                    user["coins"] = user.get("coins", 0) + coins_earned // 2
                    user["level"] = get_level(user["xp"])
                    embed.add_field(name="⚔️ ضرر!", value=f"**-{damage} HP** | باقي: **{data['boss']['hp']} HP**", inline=False)
                    embed.add_field(name="💫 مكافأة", value=f"+{xp_earned//2} XP | +{coins_earned//2} 🪙", inline=True)

                    if data["boss"]["hp"] <= 0:
                        embed.add_field(
                            name="🎊🎊 البوس انهزم! 🎊🎊",
                            value="مبروك! كل المشاركين يحصلون على مكافآت!",
                            inline=False
                        )
                        for uid, udata in data["users"].items():
                            if udata.get("boss_damage", 0) > 0:
                                udata["xp"] += data["boss"].get("xp_reward", 200)
                                udata["coins"] = udata.get("coins", 0) + data["boss"].get("coins_reward", 500)
                                udata["level"] = get_level(udata["xp"])
                                udata["boss_damage"] = 0
                        data["boss"] = None

            elif self.is_duel and self.duel_data:
                duel_id = self.duel_data["duel_id"]
                if duel_id in data.get("duels", {}):
                    duel = data["duels"][duel_id]
                    uid = str(interaction.user.id)
                    duel["results"][uid] = {"passed": passed, "total": total, "time": exec_time}
                    if len(duel["results"]) == 2:
                        await resolve_duel(interaction, duel_id)

            embed.add_field(name="⏱️ وقت التنفيذ", value=f"{exec_time}ms", inline=True)
            complexity = analyze_complexity(code)
            if complexity:
                embed.add_field(name="📈 تحليل", value=complexity, inline=False)
        else:
            embed.title = f"❌ {passed}/{total} نجحت"
            embed.description = f"**{self.challenge['title']}** ({LANG_NAMES.get(self.lang, '')})\n\n" + "\n".join(results)
            if has_error:
                embed.add_field(name="🐛 الخطأ", value=error_msg[:1024], inline=False)
            embed.add_field(name="⏱️", value=f"{exec_time}ms", inline=True)
            embed.add_field(name="💡", value="راجع وحاول مرة ثانية!", inline=False)

        save_data()
        await interaction.response.send_message(embed=embed, ephemeral=True)


class MainMenuView(discord.ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id

    @discord.ui.button(label="🏆 التحديات", style=discord.ButtonStyle.primary, row=0)
    async def challenges_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ هذه القائمة مو لك!", ephemeral=True)
            return
        await show_challenges_menu(interaction)

    @discord.ui.button(label="👤 ملفي", style=discord.ButtonStyle.success, row=0)
    async def profile_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ هذه القائمة مو لك!", ephemeral=True)
            return
        await show_profile(interaction, interaction.user)

    @discord.ui.button(label="🏅 المتصدرين", style=discord.ButtonStyle.secondary, row=0)
    async def leaderboard_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ هذه القائمة مو لك!", ephemeral=True)
            return
        await show_leaderboard(interaction)

    @discord.ui.button(label="⚔️ المبارزات", style=discord.ButtonStyle.danger, row=1)
    async def duels_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ هذه القائمة مو لك!", ephemeral=True)
            return
        await show_duels_menu(interaction)

    @discord.ui.button(label="🐉 البوس", style=discord.ButtonStyle.primary, row=1)
    async def boss_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ هذه القائمة مو لك!", ephemeral=True)
            return
        await show_boss_info(interaction)

    @discord.ui.button(label="🏪 المتجر", style=discord.ButtonStyle.success, row=1)
    async def shop_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ هذه القائمة مو لك!", ephemeral=True)
            return
        await show_shop(interaction)

    @discord.ui.button(label="💰 تحويل", style=discord.ButtonStyle.secondary, row=2)
    async def transfer_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ هذه القائمة مو لك!", ephemeral=True)
            return
        modal = TransferModal()
        await interaction.response.send_modal(modal)

    @discord.ui.button(label="🌐 تغيير اللغة", style=discord.ButtonStyle.secondary, row=2)
    async def lang_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ هذه القائمة مو لك!", ephemeral=True)
            return
        await show_lang_select(interaction)

    @discord.ui.button(label="📖 المساعدة", style=discord.ButtonStyle.secondary, row=2)
    async def help_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ هذه القائمة مو لك!", ephemeral=True)
            return
        await show_help(interaction)


class LangSelectView(discord.ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=120)
        self.user_id = user_id

    @discord.ui.button(label="🐍 Python", style=discord.ButtonStyle.success)
    async def python_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ مو لك!", ephemeral=True)
            return
        user = get_user(interaction.user.id)
        user["lang"] = "python"
        save_data()
        embed = create_main_embed(interaction.user.id)
        embed.add_field(name="✅ تم!", value="تم تغيير اللغة لـ **🐍 Python**", inline=False)
        await interaction.response.edit_message(embed=embed, view=MainMenuView(self.user_id))

    @discord.ui.button(label="⚙️ C++", style=discord.ButtonStyle.primary)
    async def cpp_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ مو لك!", ephemeral=True)
            return
        user = get_user(interaction.user.id)
        user["lang"] = "cpp"
        save_data()
        embed = create_main_embed(interaction.user.id)
        embed.add_field(name="✅ تم!", value="تم تغيير اللغة لـ **⚙️ C++**", inline=False)
        await interaction.response.edit_message(embed=embed, view=MainMenuView(self.user_id))

    @discord.ui.button(label="🟣 C#", style=discord.ButtonStyle.danger)
    async def csharp_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ مو لك!", ephemeral=True)
            return
        user = get_user(interaction.user.id)
        user["lang"] = "csharp"
        save_data()
        embed = create_main_embed(interaction.user.id)
        embed.add_field(name="✅ تم!", value="تم تغيير اللغة لـ **🟣 C#**", inline=False)
        await interaction.response.edit_message(embed=embed, view=MainMenuView(self.user_id))

    @discord.ui.button(label="🔙 رجوع", style=discord.ButtonStyle.secondary)
    async def back_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ مو لك!", ephemeral=True)
            return
        embed = create_main_embed(interaction.user.id)
        await interaction.response.edit_message(embed=embed, view=MainMenuView(self.user_id))


class ChallengesMenuView(discord.ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id

    @discord.ui.button(label="🟢 سهل", style=discord.ButtonStyle.success)
    async def easy_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ مو لك!", ephemeral=True)
            return
        await show_challenge(interaction, "easy")

    @discord.ui.button(label="🟡 متوسط", style=discord.ButtonStyle.primary)
    async def medium_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ مو لك!", ephemeral=True)
            return
        await show_challenge(interaction, "medium")

    @discord.ui.button(label="🔴 صعب", style=discord.ButtonStyle.danger)
    async def hard_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ مو لك!", ephemeral=True)
            return
        await show_challenge(interaction, "hard")

    @discord.ui.button(label="📅 تحدي اليوم", style=discord.ButtonStyle.secondary)
    async def daily_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ مو لك!", ephemeral=True)
            return
        await show_daily_challenge(interaction)

    @discord.ui.button(label="🔙 رجوع", style=discord.ButtonStyle.secondary)
    async def back_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ مو لك!", ephemeral=True)
            return
        embed = create_main_embed(interaction.user.id)
        await interaction.response.edit_message(embed=embed, view=MainMenuView(self.user_id))


class ChallengeView(discord.ui.View):
    def __init__(self, challenge, difficulty, lang, user_id):
        super().__init__(timeout=300)
        self.challenge = challenge
        self.difficulty = difficulty
        self.lang = lang
        self.user_id = user_id

    @discord.ui.button(label="📝 أرسل حلك", style=discord.ButtonStyle.success, emoji="💻")
    async def submit_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ مو لك!", ephemeral=True)
            return
        modal = SubmitCodeModal(self.challenge, self.difficulty, self.lang)
        await interaction.response.send_modal(modal)

    @discord.ui.button(label="🔄 تحدي ثاني", style=discord.ButtonStyle.primary)
    async def another_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ مو لك!", ephemeral=True)
            return
        await show_challenge(interaction, self.difficulty)

    @discord.ui.button(label="🔙 رجوع", style=discord.ButtonStyle.secondary)
    async def back_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ مو لك!", ephemeral=True)
            return
        await show_challenges_menu(interaction)


class BossAttackView(discord.ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id

    @discord.ui.button(label="⚔️ هاجم البوس!", style=discord.ButtonStyle.danger, emoji="🗡️")
    async def attack_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ مو لك!", ephemeral=True)
            return
        if not data.get("boss") or data["boss"].get("hp", 0) <= 0:
            await interaction.response.send_message("❌ ما في بوس حالياً!", ephemeral=True)
            return
        boss = data["boss"]
        boss_lang = boss.get("lang", "python")
        challenge = {
            "title": boss["title"],
            "description": boss["description"],
            "template": boss.get("template", ""),
            "test_cases": boss["test_cases"],
            "xp": boss.get("xp_reward", 200)
        }
        modal = SubmitCodeModal(challenge, "boss", boss_lang, is_boss=True)
        await interaction.response.send_modal(modal)

    @discord.ui.button(label="🔙 رجوع", style=discord.ButtonStyle.secondary)
    async def back_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ مو لك!", ephemeral=True)
            return
        embed = create_main_embed(interaction.user.id)
        await interaction.response.edit_message(embed=embed, view=MainMenuView(self.user_id))


class DuelRequestView(discord.ui.View):
    def __init__(self, challenger, opponent):
        super().__init__(timeout=60)
        self.challenger = challenger
        self.opponent = opponent

    @discord.ui.button(label="✅ أقبل!", style=discord.ButtonStyle.success)
    async def accept_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.opponent.id:
            await interaction.response.send_message("❌ هذا التحدي مو لك!", ephemeral=True)
            return

        challenger_lang = get_user_lang(self.challenger.id)
        opponent_lang = get_user_lang(self.opponent.id)

        common_langs = set()
        for lang in ["python", "cpp", "csharp"]:
            if lang in CHALLENGES:
                common_langs.add(lang)

        duel_lang = "python"
        if challenger_lang == opponent_lang and challenger_lang in common_langs:
            duel_lang = challenger_lang

        all_diffs = ["easy", "medium"]
        chosen_diff = random.choice(all_diffs)
        lang_challenges = CHALLENGES.get(duel_lang, CHALLENGES["python"])
        challenge = random.choice(lang_challenges.get(chosen_diff, lang_challenges["easy"]))

        duel_id = f"duel_{self.challenger.id}_{self.opponent.id}_{int(time.time())}"
        data.setdefault("duels", {})[duel_id] = {
            "challenger": str(self.challenger.id),
            "opponent": str(self.opponent.id),
            "challenge": challenge["title"],
            "lang": duel_lang,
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
        embed.add_field(name="🌐 اللغة", value=LANG_NAMES.get(duel_lang, duel_lang), inline=True)
        embed.add_field(name="🧪 مثال", value=f"Input: `{challenge['test_cases'][0]['input']}`\nOutput: `{challenge['test_cases'][0]['output']}`", inline=False)

        view = DuelChallengeView(challenge, duel_id, self.challenger.id, self.opponent.id, duel_lang)
        await interaction.response.edit_message(embed=embed, view=view)

    @discord.ui.button(label="❌ أرفض", style=discord.ButtonStyle.danger)
    async def decline_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.opponent.id:
            await interaction.response.send_message("❌ مو لك!", ephemeral=True)
            return
        embed = discord.Embed(
            title="❌ المبارزة مرفوضة",
            description=f"**{self.opponent.display_name}** رفض تحدي **{self.challenger.display_name}**",
            color=discord.Color.grey()
        )
        await interaction.response.edit_message(embed=embed, view=None)


class DuelChallengeView(discord.ui.View):
    def __init__(self, challenge, duel_id, challenger_id, opponent_id, lang):
        super().__init__(timeout=300)
        self.challenge = challenge
        self.duel_id = duel_id
        self.challenger_id = challenger_id
        self.opponent_id = opponent_id
        self.lang = lang

    @discord.ui.button(label="📝 أرسل حلك", style=discord.ButtonStyle.success, emoji="⚔️")
    async def submit_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        uid = str(interaction.user.id)
        if uid != str(self.challenger_id) and uid != str(self.opponent_id):
            await interaction.response.send_message("❌ مو لك!", ephemeral=True)
            return
        if self.duel_id in data.get("duels", {}) and uid in data["duels"][self.duel_id].get("results", {}):
            await interaction.response.send_message("❌ سلمت حلك بالفعل!", ephemeral=True)
            return
        duel_data = {"duel_id": self.duel_id}
        modal = SubmitCodeModal(self.challenge, "medium", self.lang, is_duel=True, duel_data=duel_data)
        await interaction.response.send_modal(modal)


class ShopView(discord.ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id

    @discord.ui.button(label="🎨 لقب مخصص - 200🪙", style=discord.ButtonStyle.primary)
    async def title_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ مو لك!", ephemeral=True)
            return
        modal = BuyTitleModal()
        await interaction.response.send_modal(modal)

    @discord.ui.button(label="⚡ 2x XP ساعة - 300🪙", style=discord.ButtonStyle.success)
    async def boost_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ مو لك!", ephemeral=True)
            return
        user = get_user(interaction.user.id)
        if user.get("coins", 0) < 300:
            await interaction.response.send_message("❌ ما عندك عملات كافية!", ephemeral=True)
            return
        user["coins"] -= 300
        user["xp_boost"] = time.time() + 3600
        save_data()
        await interaction.response.send_message(embed=discord.Embed(title="✅ تم!", description="⚡ 2x XP لمدة ساعة!", color=discord.Color.green()), ephemeral=True)

    @discord.ui.button(label="🛡️ حماية السلسلة - 150🪙", style=discord.ButtonStyle.secondary)
    async def shield_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ مو لك!", ephemeral=True)
            return
        user = get_user(interaction.user.id)
        if user.get("coins", 0) < 150:
            await interaction.response.send_message("❌ ما عندك عملات كافية!", ephemeral=True)
            return
        user["coins"] -= 150
        user["streak_shield"] = True
        save_data()
        await interaction.response.send_message(embed=discord.Embed(title="✅ تم!", description="🛡️ سلسلتك محمية!", color=discord.Color.green()), ephemeral=True)

    @discord.ui.button(label="🔙 رجوع", style=discord.ButtonStyle.secondary)
    async def back_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ مو لك!", ephemeral=True)
            return
        embed = create_main_embed(interaction.user.id)
        await interaction.response.edit_message(embed=embed, view=MainMenuView(self.user_id))


class BuyTitleModal(discord.ui.Modal, title="🎨 اشتري لقب"):
    title_input = discord.ui.TextInput(label="اللقب", style=discord.TextStyle.short, placeholder="مثال: ملك الخوارزميات", max_length=30)

    async def on_submit(self, interaction: discord.Interaction):
        user = get_user(interaction.user.id)
        if user.get("coins", 0) < 200:
            await interaction.response.send_message("❌ تحتاج 200🪙!", ephemeral=True)
            return
        user["coins"] -= 200
        user["custom_title"] = self.title_input.value
        save_data()
        await interaction.response.send_message(embed=discord.Embed(title="✅ تم!", description=f"🎨 لقبك: **{self.title_input.value}**", color=discord.Color.green()), ephemeral=True)


class TransferModal(discord.ui.Modal, title="💰 تحويل عملات"):
    user_input = discord.ui.TextInput(label="ID المستخدم", style=discord.TextStyle.short, placeholder="123456789")
    amount_input = discord.ui.TextInput(label="المبلغ", style=discord.TextStyle.short, placeholder="50")

    async def on_submit(self, interaction: discord.Interaction):
        sender = get_user(interaction.user.id)
        try:
            amount = int(self.amount_input.value)
        except ValueError:
            await interaction.response.send_message("❌ المبلغ لازم رقم!", ephemeral=True)
            return
        if amount <= 0:
            await interaction.response.send_message("❌ لازم أكبر من صفر!", ephemeral=True)
            return
        if sender.get("coins", 0) < amount:
            await interaction.response.send_message(f"❌ عندك {sender.get('coins', 0)}🪙 بس!", ephemeral=True)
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
            await interaction.response.send_message("❌ ما لقيت المستخدم!", ephemeral=True)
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
        embed = discord.Embed(title="✅ تم التحويل!", description=f"💰 **{amount}🪙** → **{target_name}**\nرصيدك: **{sender['coins']}🪙**", color=discord.Color.green())
        await interaction.response.send_message(embed=embed, ephemeral=True)


async def show_lang_select(interaction):
    user = get_user(interaction.user.id)
    current_lang = user.get("lang", "python")
    embed = discord.Embed(
        title="🌐 اختر لغة البرمجة",
        description=f"لغتك الحالية: **{LANG_NAMES.get(current_lang, current_lang)}**\n\n"
                    f"🐍 **Python** — سهلة ومناسبة للمبتدئين\n"
                    f"⚙️ **C++** — سريعة وقوية\n"
                    f"🟣 **C#** — لغة مايكروسوفت",
        color=discord.Color.blue()
    )
    await interaction.response.edit_message(embed=embed, view=LangSelectView(interaction.user.id))


async def show_challenges_menu(interaction):
    user = get_user(interaction.user.id)
    lang = user.get("lang", "python")
    lang_challenges = CHALLENGES.get(lang, CHALLENGES["python"])
    easy_count = len(lang_challenges.get("easy", []))
    med_count = len(lang_challenges.get("medium", []))
    hard_count = len(lang_challenges.get("hard", []))
    solved_count = len([s for s in user.get("solved", []) if s.startswith(lang)])
    total_available = easy_count + med_count + hard_count

    embed = discord.Embed(
        title=f"🏆 التحديات — {LANG_NAMES.get(lang, lang)}",
        description=(
            f"اختر مستوى الصعوبة:\n\n"
            f"🟢 **سهل** — {easy_count} تحديات (+20-35 XP)\n"
            f"🟡 **متوسط** — {med_count} تحديات (+55-65 XP)\n"
            f"🔴 **صعب** — {hard_count} تحديات (+90-110 XP)\n"
            f"📅 **تحدي اليوم** — مكافأة 1.5x!\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"✅ حليت: **{solved_count}/{total_available}** في {LANG_NAMES.get(lang, lang)}"
        ),
        color=discord.Color.gold()
    )
    await interaction.response.edit_message(embed=embed, view=ChallengesMenuView(interaction.user.id))


async def show_challenge(interaction, difficulty):
    user = get_user(interaction.user.id)
    lang = user.get("lang", "python")
    lang_challenges = CHALLENGES.get(lang, CHALLENGES["python"])

    if difficulty not in lang_challenges or not lang_challenges[difficulty]:
        await interaction.response.send_message(f"❌ ما في تحديات {difficulty} لـ {LANG_NAMES.get(lang, lang)} حالياً!", ephemeral=True)
        return

    available = lang_challenges[difficulty]
    unsolved = [c for c in available if f"{lang}_{difficulty}_{c['title']}" not in user.get("solved", [])]

    if not unsolved:
        embed = discord.Embed(
            title="🎉 حليت كل التحديات!",
            description=f"ما في تحديات جديدة في مستوى **{difficulty}** لـ **{LANG_NAMES.get(lang, lang)}**!\nجرب مستوى ثاني أو لغة ثانية 💪",
            color=discord.Color.gold()
        )
        await interaction.response.edit_message(embed=embed, view=ChallengesMenuView(interaction.user.id))
        return

    challenge = random.choice(unsolved)
    diff_map = {"easy": "🟢 سهل", "medium": "🟡 متوسط", "hard": "🔴 صعب"}
    color_map = {"easy": discord.Color.green(), "medium": discord.Color.gold(), "hard": discord.Color.red()}

    embed = discord.Embed(
        title=f"{diff_map[difficulty]} | {challenge['title']}",
        description=f"**{LANG_NAMES.get(lang, lang)}**\n\n{challenge['description']}",
        color=color_map[difficulty]
    )
    embed.add_field(
        name="🧪 أمثلة",
        value="\n".join([f"Input: `{tc['input']}` → Output: `{tc['output']}`" for tc in challenge["test_cases"][:2]]),
        inline=False
    )
    embed.add_field(name="💫 المكافأة", value=f"+{challenge['xp']} XP | +{challenge['xp']//2} 🪙", inline=True)
    embed.add_field(name="🧪 اختبارات", value=f"{len(challenge['test_cases'])}", inline=True)

    template = challenge.get("template", "")
    if template:
        display_template = template[:300] + "..." if len(template) > 300 else template
        lang_code = {"python": "python", "cpp": "cpp", "csharp": "csharp"}.get(lang, "")
        embed.add_field(name="📝 القالب", value=f"```{lang_code}\n{display_template}\n```", inline=False)

    view = ChallengeView(challenge, difficulty, lang, interaction.user.id)
    await interaction.response.edit_message(embed=embed, view=view)


async def show_daily_challenge(interaction):
    user = get_user(interaction.user.id)
    lang = user.get("lang", "python")
    today = datetime.now().strftime("%Y-%m-%d")

    daily_key = f"daily_{lang}"
    if data.get("last_challenge_date") != today or not data.get(daily_key):
        lang_challenges = CHALLENGES.get(lang, CHALLENGES["python"])
        all_c = []
        for diff, challs in lang_challenges.items():
            for c in challs:
                all_c.append((diff, c))
        if all_c:
            diff, challenge = random.choice(all_c)
            data[daily_key] = {"difficulty": diff, "challenge": challenge}
            data["last_challenge_date"] = today
            save_data()

    dc = data.get(daily_key)
    if not dc:
        await interaction.response.send_message("❌ ما في تحدي يومي حالياً!", ephemeral=True)
        return

    challenge = dc["challenge"]
    difficulty = dc["difficulty"]
    diff_map = {"easy": "🟢 سهل", "medium": "🟡 متوسط", "hard": "🔴 صعب"}
    color_map = {"easy": discord.Color.green(), "medium": discord.Color.gold(), "hard": discord.Color.red()}

    daily_id = f"{lang}_{difficulty}_{challenge['title']}_daily_{today}"
    already_solved = daily_id in user.get("solved", [])

    bonus_xp = int(challenge["xp"] * 1.5)
    embed = discord.Embed(
        title=f"📅 تحدي اليوم | {diff_map[difficulty]} | {LANG_NAMES.get(lang, lang)}",
        description=f"**{challenge['title']}**\n\n{challenge['description']}",
        color=color_map[difficulty]
    )
    embed.add_field(
        name="🧪 أمثلة",
        value="\n".join([f"Input: `{tc['input']}` → Output: `{tc['output']}`" for tc in challenge["test_cases"][:2]]),
        inline=False
    )
    embed.add_field(name="💫 مكافأة مضاعفة!", value=f"+{bonus_xp} XP | +{bonus_xp//2} 🪙", inline=True)

    if already_solved:
        embed.add_field(name="⚠️", value="حليت تحدي اليوم بالفعل! ارجع بكرة 🌅", inline=False)
        embed.color = discord.Color.orange()
        view = discord.ui.View(timeout=120)
        back_btn = discord.ui.Button(label="🔙 رجوع", style=discord.ButtonStyle.secondary)
        async def back_cb(inter):
            if inter.user.id != interaction.user.id:
                await inter.response.send_message("❌ مو لك!", ephemeral=True)
                return
            await show_challenges_menu(inter)
        back_btn.callback = back_cb
        view.add_item(back_btn)
        await interaction.response.edit_message(embed=embed, view=view)
        return

    daily_challenge = challenge.copy()
    daily_challenge["xp"] = bonus_xp

    class DailyChallengeView(discord.ui.View):
        def __init__(self):
            super().__init__(timeout=300)

        @discord.ui.button(label="📝 أرسل حلك", style=discord.ButtonStyle.success)
        async def submit_btn(self, inter, button):
            if inter.user.id != interaction.user.id:
                await inter.response.send_message("❌ مو لك!", ephemeral=True)
                return
            modal = SubmitCodeModal(daily_challenge, difficulty, lang)
            await inter.response.send_modal(modal)

        @discord.ui.button(label="🔙 رجوع", style=discord.ButtonStyle.secondary)
        async def back_btn(self, inter, button):
            if inter.user.id != interaction.user.id:
                await inter.response.send_message("❌ مو لك!", ephemeral=True)
                return
            await show_challenges_menu(inter)

    await interaction.response.edit_message(embed=embed, view=DailyChallengeView())


async def show_profile(interaction, target_user):
    user = get_user(target_user.id)
    level = user["level"]
    xp = user["xp"]
    next_xp = xp_for_next_level(level)
    prev_xp = LEVEL_THRESHOLDS[level] if level < len(LEVEL_THRESHOLDS) else 0

    if next_xp == float('inf'):
        progress_bar = create_progress_bar(1, 1)
        progress_text = "MAX! 🏆"
    else:
        curr = xp - prev_xp
        needed = next_xp - prev_xp
        progress_bar = create_progress_bar(curr, needed)
        progress_text = f"{curr}/{needed} XP"

    lang = user.get("lang", "python")
    custom_title = user.get("custom_title", "")
    title_text = f'「{custom_title}」\n' if custom_title else ""

    embed = discord.Embed(
        title=f"👤 ملف {target_user.display_name}",
        color=discord.Color.from_rgb(88, 101, 242)
    )
    embed.set_thumbnail(url=target_user.display_avatar.url)
    embed.description = (
        f"{title_text}"
        f"**Lv.{level}** — {get_level_title(level)}\n"
        f"{progress_bar}\n{progress_text}\n"
        f"🌐 اللغة: **{LANG_NAMES.get(lang, lang)}**\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━"
    )
    embed.add_field(name="💫 XP", value=f"**{xp}**", inline=True)
    embed.add_field(name="🪙 عملات", value=f"**{user.get('coins', 0)}**", inline=True)
    embed.add_field(name="🔥 سلسلة", value=f"**{user.get('streak', 0)}** أيام", inline=True)
    embed.add_field(name="✅ محلول", value=f"**{user.get('total_solved', 0)}**", inline=True)
    embed.add_field(name="⚔️ فوز", value=f"**{user.get('duels_won', 0)}**", inline=True)
    embed.add_field(name="💔 خسارة", value=f"**{user.get('duels_lost', 0)}**", inline=True)

    badges = user.get("badges", [])
    badge_map = {
        "first_solve": "🌟", "solver_10": "⭐", "solver_50": "💎",
        "streak_7": "🔥", "streak_30": "🌈", "duelist": "⚔️",
        "warrior": "🗡️", "boss_killer": "🐉", "rich": "💰",
        "level_10": "👑", "level_20": "🏛️"
    }
    if badges:
        embed.add_field(name="🏅 شارات", value=" ".join([badge_map.get(b, "🏅") for b in badges]), inline=False)
    else:
        embed.add_field(name="🏅 شارات", value="ما عندك شارات بعد", inline=False)

    if user.get("xp_boost") and user["xp_boost"] > time.time():
        remaining = int(user["xp_boost"] - time.time()) // 60
        embed.add_field(name="⚡ بوست", value=f"2x XP — باقي {remaining} دقيقة", inline=False)

    view = discord.ui.View(timeout=120)
    back_btn = discord.ui.Button(label="🔙 رجوع", style=discord.ButtonStyle.secondary)
    async def back_cb(inter):
        if inter.user.id != interaction.user.id:
            await inter.response.send_message("❌ مو لك!", ephemeral=True)
            return
        e = create_main_embed(interaction.user.id)
        await inter.response.edit_message(embed=e, view=MainMenuView(interaction.user.id))
    back_btn.callback = back_cb
    view.add_item(back_btn)

    await interaction.response.edit_message(embed=embed, view=view)


async def show_leaderboard(interaction):
    if not data["users"]:
        embed = discord.Embed(title="🏅 المتصدرين", description="ما في لاعبين بعد!", color=discord.Color.gold())
        view = discord.ui.View(timeout=120)
        back_btn = discord.ui.Button(label="🔙 رجوع", style=discord.ButtonStyle.secondary)
        async def back_cb(inter):
            e = create_main_embed(interaction.user.id)
            await inter.response.edit_message(embed=e, view=MainMenuView(interaction.user.id))
        back_btn.callback = back_cb
        view.add_item(back_btn)
        await interaction.response.edit_message(embed=embed, view=view)
        return

    sorted_users = sorted(data["users"].items(), key=lambda x: x[1].get("xp", 0), reverse=True)
    medals = ["🥇", "🥈", "🥉"]
    text = ""

    for i, (uid, udata) in enumerate(sorted_users[:15]):
        try:
            member = interaction.guild.get_member(int(uid))
            name = member.display_name if member else f"User#{uid[:6]}"
        except:
            name = f"User#{uid[:6]}"
        medal = medals[i] if i < 3 else f"**{i+1}.**"
        level = udata.get("level", 0)
        text += f"{medal} **{name}** — {udata.get('xp', 0)} XP (Lv.{level})\n"

    embed = discord.Embed(title="🏅 لوحة المتصدرين", description=text, color=discord.Color.gold())

    uid = str(interaction.user.id)
    for i, (u, _) in enumerate(sorted_users):
        if u == uid:
            embed.add_field(name="📊 ترتيبك", value=f"**#{i+1}**", inline=False)
            break

    embed.set_footer(text=f"إجمالي: {len(sorted_users)} مبرمج")

    view = discord.ui.View(timeout=120)
    back_btn = discord.ui.Button(label="🔙 رجوع", style=discord.ButtonStyle.secondary)
    async def back_cb(inter):
        if inter.user.id != interaction.user.id:
            await inter.response.send_message("❌ مو لك!", ephemeral=True)
            return
        e = create_main_embed(interaction.user.id)
        await inter.response.edit_message(embed=e, view=MainMenuView(interaction.user.id))
    back_btn.callback = back_cb
    view.add_item(back_btn)

    await interaction.response.edit_message(embed=embed, view=view)


async def show_duels_menu(interaction):
    user = get_user(interaction.user.id)
    total = user.get('duels_won', 0) + user.get('duels_lost', 0)
    winrate = round(user.get('duels_won', 0) / total * 100) if total > 0 else 0

    embed = discord.Embed(
        title="⚔️ المبارزات",
        description=(
            "تحدى أي عضو!\n\n"
            "**كيف تشتغل:**\n"
            "1️⃣ `/duel @اسم`\n"
            "2️⃣ الشخص يقبل أو يرفض\n"
            "3️⃣ البوت يعطيكم تحدي\n"
            "4️⃣ أسرع حل صح يكسب!\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🏆 فوز: **{user.get('duels_won', 0)}** | 💔 خسارة: **{user.get('duels_lost', 0)}**\n"
            f"📊 نسبة الفوز: **{winrate}%**"
        ),
        color=discord.Color.red()
    )

    view = discord.ui.View(timeout=120)
    back_btn = discord.ui.Button(label="🔙 رجوع", style=discord.ButtonStyle.secondary)
    async def back_cb(inter):
        if inter.user.id != interaction.user.id:
            await inter.response.send_message("❌ مو لك!", ephemeral=True)
            return
        e = create_main_embed(interaction.user.id)
        await inter.response.edit_message(embed=e, view=MainMenuView(interaction.user.id))
    back_btn.callback = back_cb
    view.add_item(back_btn)

    await interaction.response.edit_message(embed=embed, view=view)


async def show_boss_info(interaction):
    if not data.get("boss") or data["boss"].get("hp", 0) <= 0:
        spawn_boss()

    boss = data.get("boss")
    if not boss:
        embed = discord.Embed(title="🐉 البوس", description="ما في بوس! انتظر...", color=discord.Color.dark_grey())
        await interaction.response.edit_message(embed=embed, view=MainMenuView(interaction.user.id))
        return

    hp_bar = create_progress_bar(boss["hp"], boss.get("max_hp", 500), 20)
    boss_lang = boss.get("lang", "python")

    embed = discord.Embed(
        title=f"🐉 بوس: {boss['title']}",
        description=(
            f"🌐 اللغة: **{LANG_NAMES.get(boss_lang, boss_lang)}**\n\n"
            f"**{boss['description']}**\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"❤️ HP: {boss['hp']}/{boss.get('max_hp', 500)}\n"
            f"{hp_bar}\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━"
        ),
        color=discord.Color.dark_red()
    )
    embed.add_field(name="🎁 مكافأة", value=f"+{boss.get('xp_reward', 200)} XP | +{boss.get('coins_reward', 500)} 🪙", inline=False)

    top_dmg = sorted(
        [(uid, udata.get("boss_damage", 0)) for uid, udata in data["users"].items() if udata.get("boss_damage", 0) > 0],
        key=lambda x: x[1], reverse=True
    )[:5]

    if top_dmg:
        dmg_text = ""
        for i, (uid, dmg) in enumerate(top_dmg):
            try:
                member = interaction.guild.get_member(int(uid))
                name = member.display_name if member else f"User#{uid[:6]}"
            except:
                name = f"User#{uid[:6]}"
            dmg_text += f"**{i+1}.** {name} — {dmg} ضرر\n"
        embed.add_field(name="⚔️ أكثر ضرر", value=dmg_text, inline=False)

    embed.add_field(name="📝 كيف تهاجم؟", value="حل التحدي = 30-80 ضرر عشوائي!", inline=False)

    user_lang = get_user_lang(interaction.user.id)
    if user_lang != boss_lang:
        embed.add_field(name="⚠️ تنبيه", value=f"البوس بلغة **{LANG_NAMES.get(boss_lang, boss_lang)}** ولغتك **{LANG_NAMES.get(user_lang, user_lang)}**\nالحل لازم يكون بلغة البوس!", inline=False)

    await interaction.response.edit_message(embed=embed, view=BossAttackView(interaction.user.id))


async def show_shop(interaction):
    user = get_user(interaction.user.id)
    embed = discord.Embed(
        title="🏪 المتجر",
        description=(
            f"رصيدك: **{user.get('coins', 0)}** 🪙\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"🎨 **لقب مخصص** — 200🪙\n"
            f"⚡ **2x XP ساعة** — 300🪙\n"
            f"🛡️ **حماية السلسلة** — 150🪙"
        ),
        color=discord.Color.purple()
    )
    await interaction.response.edit_message(embed=embed, view=ShopView(interaction.user.id))


async def show_help(interaction):
    embed = discord.Embed(
        title="📖 دليل Code Arena",
        description="ساحة البرمجة التنافسية!",
        color=discord.Color.blue()
    )
    embed.add_field(
        name="🎮 الأوامر",
        value="`/code` — القائمة الرئيسية\n`/help` — المساعدة\n`/duel @اسم` — مبارزة\n`/pay @اسم المبلغ` — تحويل عملات\n`/profile` — الملف\n`/leaderboard` — المتصدرين\n`/lang` — تغيير اللغة",
        inline=False
    )
    embed.add_field(
        name="🌐 اللغات المدعومة",
        value="🐍 Python | ⚙️ C++ | 🟣 C#",
        inline=False
    )
    embed.add_field(
        name="📝 كيف تحل؟",
        value="1. اختر لغة من `/lang` أو القائمة\n2. اختر تحدي\n3. اكتب الكود الكامل (مع input/output)\n4. البوت يختبر تلقائياً!",
        inline=False
    )
    embed.add_field(
        name="⚠️ مهم",
        value="• كل تحدي تقدر تحله مرة واحدة بس!\n• التحديات تختلف حسب اللغة\n• الأوامر تختفي تلقائياً\n• النتائج خاصة بك",
        inline=False
    )

    view = discord.ui.View(timeout=120)
    back_btn = discord.ui.Button(label="🔙 رجوع", style=discord.ButtonStyle.secondary)
    async def back_cb(inter):
        if inter.user.id != interaction.user.id:
            await inter.response.send_message("❌ مو لك!", ephemeral=True)
            return
        e = create_main_embed(interaction.user.id)
        await inter.response.edit_message(embed=e, view=MainMenuView(interaction.user.id))
    back_btn.callback = back_cb
    view.add_item(back_btn)

    await interaction.response.edit_message(embed=embed, view=view)


async def resolve_duel(interaction, duel_id):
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
        winner_id, loser_id = challenger_id, opponent_id
    elif o_passed > c_passed:
        winner_id, loser_id = opponent_id, challenger_id
    elif c_time < o_time:
        winner_id, loser_id = challenger_id, opponent_id
    elif o_time < c_time:
        winner_id, loser_id = opponent_id, challenger_id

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
            w_member = interaction.guild.get_member(int(winner_id))
            l_member = interaction.guild.get_member(int(loser_id))
            w_name = w_member.display_name if w_member else "???"
            l_name = l_member.display_name if l_member else "???"
        except:
            w_name, l_name = "???", "???"

        embed = discord.Embed(
            title="⚔️ نتيجة المبارزة!",
            description=f"🏆 **{w_name}** فاز على **{l_name}**!",
            color=discord.Color.gold()
        )
        embed.add_field(name="🎁 مكافآت", value=f"🏆 الفائز: +100 XP +75🪙\n💔 الخاسر: +25 XP", inline=False)
    else:
        embed = discord.Embed(title="⚔️ تعادل!", description="🤝 نفس المستوى والسرعة!", color=discord.Color.blue())
        for uid in [challenger_id, opponent_id]:
            u = get_user(int(uid))
            u["xp"] += 50
            u["level"] = get_level(u["xp"])

    save_data()
    if duel_id in data.get("duels", {}):
        del data["duels"][duel_id]
        save_data()

    await interaction.channel.send(embed=embed)


@bot.event
async def on_ready():
    print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"  🤖 Code Arena Bot v3.0")
    print(f"  ✅ {bot.user} متصل!")
    print(f"  📡 السيرفرات: {len(bot.guilds)}")
    print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━")
    try:
        synced = await bot.tree.sync()
        print(f"  🔄 {len(synced)} أمر")
    except Exception as e:
        print(f"  ❌ {e}")
    if not data.get("boss"):
        spawn_boss()
    cleanup_messages.start()
    boss_respawn.start()


@tasks.loop(minutes=5)
async def cleanup_messages():
    now = time.time()
    for cid, messages in list(data.get("bot_messages", {}).items()):
        old = [m for m in messages if now - m["time"] > 300]
        for msg_data in old:
            try:
                channel = bot.get_channel(int(cid))
                if channel:
                    msg = await channel.fetch_message(msg_data["id"])
                    await msg.delete()
            except:
                pass
        data["bot_messages"][cid] = [m for m in messages if now - m["time"] <= 300]
    save_data()


@tasks.loop(hours=1)
async def boss_respawn():
    if not data.get("boss") or data["boss"].get("hp", 0) <= 0:
        spawn_boss()
    elif data["boss"].get("spawned") and time.time() - data["boss"]["spawned"] > 604800:
        spawn_boss()


@bot.tree.command(name="code", description="🤖 افتح Code Arena")
async def code_command(interaction: discord.Interaction):
    get_user(interaction.user.id)
    embed = create_main_embed(interaction.user.id)
    await interaction.response.send_message(embed=embed, view=MainMenuView(interaction.user.id), ephemeral=True)


@bot.tree.command(name="help", description="📖 المساعدة")
async def help_command(interaction: discord.Interaction):
    embed = discord.Embed(
        title="📖 دليل Code Arena",
        description="الأوامر:\n`/code` — القائمة\n`/help` — المساعدة\n`/duel @اسم` — مبارزة\n`/pay @اسم المبلغ` — تحويل\n`/profile` — الملف\n`/leaderboard` — المتصدرين\n`/lang` — تغيير اللغة",
        color=discord.Color.blue()
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="lang", description="🌐 تغيير لغة البرمجة")
@app_commands.describe(language="اختر اللغة")
@app_commands.choices(language=[
    app_commands.Choice(name="🐍 Python", value="python"),
    app_commands.Choice(name="⚙️ C++", value="cpp"),
    app_commands.Choice(name="🟣 C#", value="csharp")
])
async def lang_command(interaction: discord.Interaction, language: app_commands.Choice[str]):
    user = get_user(interaction.user.id)
    user["lang"] = language.value
    save_data()
    embed = discord.Embed(
        title="✅ تم تغيير اللغة!",
        description=f"لغتك الآن: **{language.name}**",
        color=discord.Color.green()
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="duel", description="⚔️ تحدي عضو")
@app_commands.describe(opponent="العضو")
async def duel_command(interaction: discord.Interaction, opponent: discord.User):
    if opponent.id == interaction.user.id:
        await interaction.response.send_message("❌ ما تقدر تتحدى نفسك!", ephemeral=True)
        return
    if opponent.bot:
        await interaction.response.send_message("❌ ما تقدر تتحدى بوت!", ephemeral=True)
        return
    embed = discord.Embed(
        title="⚔️ طلب مبارزة!",
        description=f"**{interaction.user.display_name}** يتحدى **{opponent.display_name}**!\n\n🏆 الفائز: +100 XP +75🪙",
        color=discord.Color.red()
    )
    view = DuelRequestView(interaction.user, opponent)
    await interaction.response.send_message(content=f"{opponent.mention}", embed=embed, view=view)
    try:
        sent = await interaction.original_response()
        track_bot_message(interaction.channel_id, sent.id)
    except:
        pass


@bot.tree.command(name="pay", description="💰 تحويل عملات")
@app_commands.describe(user="العضو", amount="المبلغ")
async def pay_command(interaction: discord.Interaction, user: discord.User, amount: int):
    if user.id == interaction.user.id:
        await interaction.response.send_message("❌ ما تقدر تحول لنفسك!", ephemeral=True)
        return
    if amount <= 0:
        await interaction.response.send_message("❌ لازم أكبر من صفر!", ephemeral=True)
        return
    sender = get_user(interaction.user.id)
    if sender.get("coins", 0) < amount:
        await interaction.response.send_message(f"❌ عندك {sender.get('coins', 0)}🪙 بس!", ephemeral=True)
        return
    receiver = get_user(user.id)
    sender["coins"] -= amount
    receiver["coins"] = receiver.get("coins", 0) + amount
    save_data()
    embed = discord.Embed(
        title="✅ تم!",
        description=f"💰 **{amount}🪙** → **{user.display_name}**\nرصيدك: **{sender['coins']}🪙**",
        color=discord.Color.green()
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="profile", description="👤 الملف الشخصي")
@app_commands.describe(user="العضو (اختياري)")
async def profile_command(interaction: discord.Interaction, user: Optional[discord.User] = None):
    target = user or interaction.user
    u = get_user(target.id)
    level = u["level"]
    xp = u["xp"]
    next_xp = xp_for_next_level(level)
    prev_xp = LEVEL_THRESHOLDS[level] if level < len(LEVEL_THRESHOLDS) else 0
    if next_xp == float('inf'):
        pbar = create_progress_bar(1, 1)
        ptxt = "MAX! 🏆"
    else:
        pbar = create_progress_bar(xp - prev_xp, next_xp - prev_xp)
        ptxt = f"{xp - prev_xp}/{next_xp - prev_xp} XP"
    lang = u.get("lang", "python")
    ct = u.get("custom_title", "")
    tt = f'「{ct}」\n' if ct else ""
    embed = discord.Embed(title=f"👤 {target.display_name}", color=discord.Color.from_rgb(88, 101, 242))
    embed.set_thumbnail(url=target.display_avatar.url)
    embed.description = f"{tt}**Lv.{level}** {get_level_title(level)}\n{pbar}\n{ptxt}\n🌐 {LANG_NAMES.get(lang, lang)}"
    embed.add_field(name="💫 XP", value=f"**{xp}**", inline=True)
    embed.add_field(name="🪙", value=f"**{u.get('coins', 0)}**", inline=True)
    embed.add_field(name="🔥", value=f"**{u.get('streak', 0)}**", inline=True)
    embed.add_field(name="✅", value=f"**{u.get('total_solved', 0)}**", inline=True)
    embed.add_field(name="⚔️", value=f"**{u.get('duels_won', 0)}**", inline=True)
    embed.add_field(name="💔", value=f"**{u.get('duels_lost', 0)}**", inline=True)
    badges = u.get("badges", [])
    bmap = {"first_solve": "🌟", "solver_10": "⭐", "solver_50": "💎", "streak_7": "🔥", "streak_30": "🌈", "duelist": "⚔️", "warrior": "🗡️", "boss_killer": "🐉", "rich": "💰", "level_10": "👑", "level_20": "🏛️"}
    if badges:
        embed.add_field(name="🏅", value=" ".join([bmap.get(b, "🏅") for b in badges]), inline=False)
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="leaderboard", description="🏅 المتصدرين")
async def leaderboard_command(interaction: discord.Interaction):
    if not data["users"]:
        await interaction.response.send_message(embed=discord.Embed(title="🏅", description="ما في لاعبين!", color=discord.Color.gold()), ephemeral=True)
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
    embed = discord.Embed(title="🏅 المتصدرين", description=text, color=discord.Color.gold())
    await interaction.response.send_message(embed=embed, ephemeral=True)


TOKEN = os.environ.get("DISCORD_TOKEN") or os.environ.get("TOKEN")
if not TOKEN:
    print("❌ ضع DISCORD_TOKEN في Environment Variables!")
    exit(1)

bot.run(TOKEN)