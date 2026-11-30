"""UTM-генератор Клиент24. CLI: klient24-utm URL --source X --medium Y"""
import argparse, urllib.parse

def build_utm(url, source, medium, campaign="", content=""):
    params = {"utm_source": source, "utm_medium": medium}
    if campaign: params["utm_campaign"] = campaign
    if content:  params["utm_content"] = content
    return url + ("&" if "?" in url else "?") + urllib.parse.urlencode(params)

def main():
    p = argparse.ArgumentParser(description="Генератор UTM-ссылок (Klient24)")
    p.add_argument("url"); p.add_argument("--source", required=True)
    p.add_argument("--medium", required=True)
    p.add_argument("--campaign", default=""); p.add_argument("--content", default="")
    a = p.parse_args()
    print(build_utm(a.url, a.source, a.medium, a.campaign, a.content))

if __name__ == "__main__":
    main()
