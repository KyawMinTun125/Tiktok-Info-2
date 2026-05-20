import requests
import json
import re
import time

def get_tiktok_user_info(username):
    """
    TikTok username ထည့်ရင် user info နဲ့ video အချက်အလက်တွေ ထုတ်ပေးမယ်
    """
    url = f"https://www.tiktok.com/@{username}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
    }
    
    try:
        print(f"\n🔍 {url} ကို စစ်ဆေးနေပါသည်...")
        response = requests.get(url, headers=headers, timeout=15)
        
        if response.status_code != 200:
            print(f"❌ မအောင်မြင်ပါ။ Status code: {response.status_code}")
            return None
        
        # HTML ထဲက JSON data ကို ရှာပါ
        html = response.text
        
        # Pattern 1: <script id="__UNIVERSAL_DATA_FALLBACK__" type="application/json">
        pattern1 = r'<script id="__UNIVERSAL_DATA_FALLBACK__" type="application/json">(.*?)</script>'
        match = re.search(pattern1, html, re.DOTALL)
        
        if not match:
            # Pattern 2: တစ်ခါတလေ ဒီပုံစံလည်းရှိတယ်
            pattern2 = r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>'
            match = re.search(pattern2, html, re.DOTALL)
        
        if not match:
            print("❌ JSON data မတွေ့ပါ။ TikTok က structure ပြောင်းထားနိုင်ပါတယ်။")
            return None
        
        data = json.loads(match.group(1))
        
        # User data ကို ထုတ်ယူဖို့ လမ်းကြောင်းရှာပါ
        user_data = None
        
        # နည်းလမ်း 1
        if "__DEFAULT_SCOPE__" in data:
            scope = data["__DEFAULT_SCOPE__"]
            if "webapp.user-detail" in scope:
                user_data = scope["webapp.user-detail"]["userInfo"]
        
        # နည်းလမ်း 2
        if not user_data and "props" in data:
            page_props = data["props"]["pageProps"]
            if "userInfo" in page_props:
                user_data = page_props["userInfo"]
        
        if not user_data:
            print("❌ User data ကို ခွဲထုတ်မရပါ။")
            return None
        
        # ရလဒ်ကို ပြန်စီစဉ်ပါ
        user = user_data.get("user", {})
        stats = user_data.get("stats", {})
        
        result = {
            "username": user.get("uniqueId", username),
            "nickname": user.get("nickname", ""),
            "bio": user.get("signature", ""),
            "avatar": user.get("avatarThumb", ""),
            "follower_count": stats.get("followerCount", 0),
            "following_count": stats.get("followingCount", 0),
            "video_count": stats.get("videoCount", 0),
            "heart_count": stats.get("heartCount", 0)
        }
        
        return result
        
    except requests.exceptions.Timeout:
        print("❌ Connection timeout ။ အင်တာနက် နှေးနေပါသလား။")
    except requests.exceptions.ConnectionError:
        print("❌ Connection error ။ GitHub အကောင့်ကို ဖုန်းက ပိတ်ထားသလား။ VPN စမ်းသုံးကြည့်ပါ။")
    except json.JSONDecodeError:
        print("❌ JSON parse မရပါ။ TikTok page structure ပြောင်းသွားပြီဖြစ်နိုင်ပါတယ်။")
    except Exception as e:
        print(f"❌ အမှားတစ်ခုဖြစ်သွားပါသည်: {e}")
    
    return None

def main():
    print("=" * 40)
    print("🎵 TikTok Data Scraper (Unofficial)")
    print("=" * 40)
    print("\nသတိပြုရန် - ဒါက unofficial နည်းလမ်းဖြစ်လို့ TikTok ရဲ့ anti-bot စနစ်ကို မခံနိုင်ပါ။")
    print("စမ်းသပ်ရုံအတွက်သာ သင့်တော်ပါတယ်။\n")
    
    username = input("👉 TikTok Username ထည့်ပါ (ဥပမာ - tiktok) : ").strip()
    
    if not username:
        print("❌ Username မထည့်ပါ။")
        return
    
    result = get_tiktok_user_info(username)
    
    if result:
        print("\n" + "=" * 40)
        print("✅ တွေ့ရှိချက်များ")
        print("=" * 40)
        print(f"👤 Username    : @{result['username']}")
        print(f"📛 နာမည်      : {result['nickname']}")
        print(f"📝 Bio         : {result['bio'][:100] if result['bio'] else '(မရှိပါ)'}")
        print(f"👥 Followers   : {result['follower_count']:,}")
        print(f"👣 Following   : {result['following_count']:,}")
        print(f"🎬 Videos      : {result['video_count']:,}")
        print(f"❤️ Total likes : {result['heart_count']:,}")
        print("=" * 40)
        
        # Video stats ထပ်ယူချင်ရင် နောက်ထပ် request လုပ်လို့ရတယ်
        print("\n📹 နောက်ဆုံး video ၅ ခုရဲ့ stats ယူရန် y နှိပ်ပါ။")
        more = input("ယူမလား? (y/n): ").strip().lower()
        if more == 'y':
            get_recent_videos(username)
    else:
        print("\n⚠️ Data ရယူမရပါ။ အကြောင်းရင်းများ:")
        print("1. Username မှားနေခြင်း")
        print("2. အင်တာနက် အနှောင့်အယှက်ရှိခြင်း (VPN စမ်းသုံးပါ)")
        print("3. TikTok က bot လား စစ်နေခြင်း (proxies လိုအပ်နိုင်)")

def get_recent_videos(username):
    """နောက်ဆုံး video ၅ ခုရဲ့ like/comment အရေအတွက်ကို ယူမယ်"""
    url = f"https://www.tiktok.com/@{username}"
    headers = {"User-Agent": "Mozilla/5.0 (Linux; Android 10; K) Chrome/120"}
    
    try:
        response = requests.get(url, headers=headers, timeout=15)
        html = response.text
        
        # Video list ကို ရှာဖွေမယ် (JSON ထဲက ထုတ်ယူရခက်လို့ regex အကြမ်းသုံးမယ်)
        pattern = r'"video":{"id":"(\d+)"[^}]*"stats":{"diggCount":(\d+),"commentCount":(\d+),"shareCount":\d+}'
        matches = re.findall(pattern, html)
        
        if matches:
            print("\n📹 နောက်ဆုံး videos:")
            for i, (vid_id, likes, comments) in enumerate(matches[:5], 1):
                print(f"  {i}. Likes: {int(likes):,} | Comments: {int(comments):,} | ID: {vid_id}")
        else:
            print("❌ Video stats ရှာမတွေ့ပါ။")
    except Exception as e:
        print(f"❌ Video stats ယူရာမှာ error: {e}")

if __name__ == "__main__":
    main()
