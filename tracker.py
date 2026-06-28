import firebase_admin
from firebase_admin import credentials, firestore
from scraper import get_price
from emailer import send_price_alert
import schedule
import time
from datetime import datetime

# Initialize Firebase
cred = credentials.Certificate("serviceAccountKey.json")
firebase_admin.initialize_app(cred)
db = firestore.client()

def check_prices():
    print(f"\n🔍 Checking prices at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Get all tracked products from Firestore
    products_ref = db.collection("tracked_products")
    products = products_ref.stream()

    for doc in products:
        data = doc.to_dict()
        url = data.get("url")
        threshold = data.get("threshold")
        email = data.get("email")
        doc_id = doc.id

        print(f"  Checking: {url[:60]}...")

        result = get_price(url)

        if result:
            current_price = result["price"]
            product_title = result["title"]
            site = result["site"]

            print(f"  Current price: ₹{current_price} | Threshold: ₹{threshold}")

            # Update price history in Firestore
            db.collection("tracked_products").document(doc_id).update({
                "last_price": current_price,
                "last_checked": datetime.now().isoformat(),
                "product_title": product_title,
            })

            # Send alert if price dropped below threshold
            if current_price <= threshold:
                last_alerted = data.get("last_alerted_price", float("inf"))

                # Only alert if price is lower than last alert
                if current_price < last_alerted:
                    print(f"  🎉 Price below threshold! Sending alert...")
                    success = send_price_alert(
                        email, product_title, current_price, threshold, url, site
                    )
                    if success:
                        db.collection("tracked_products").document(doc_id).update({
                            "last_alerted_price": current_price,
                        })
        else:
            print(f"  ⚠️  Could not fetch price for {url[:60]}")

    print("✅ Price check complete.\n")


def main():
    print("🚀 Price Tracker Started!")
    print("📧 Monitoring products and sending alerts...")
    print("⏰ Checking prices every 6 hours (you can change this)\n")

    # Run once immediately
    check_prices()

    # Then run every 6 hours
    schedule.every(6).hours.do(check_prices)

    # Keep running
    while True:
        schedule.run_pending()
        time.sleep(60)


if __name__ == "__main__":
    main()