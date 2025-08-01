import azure.functions as func
import logging
import json
import base64

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

@app.route(route="")
def analyze_trip(req: func.HttpRequest) -> func.HttpResponse:
    try:
        input_data = req.get_json()
        trips = input_data if isinstance(input_data, list) else [input_data]

        results = []

        for record in trips:
            content = record.get("ContentData", {})

            # Decode ContentData if it's a base64 string
            if isinstance(content, str):
                try:
                    decoded_bytes = base64.b64decode(content)
                    content = json.loads(decoded_bytes)
                except Exception as e:
                    logging.error(f"Failed to decode base64 content: {e}")
                    return func.HttpResponse("Invalid Base64 ContentData", status_code=400)

            vendor = content.get("vendorID")
            distance = float(content.get("tripDistance", 0))
            passenger_count = int(content.get("passengerCount", 0))
            payment = str(content.get("paymentType"))

            insights = []

            if distance > 10:
                insights.append("LongTrip")
            if passenger_count > 4:
                insights.append("GroupRide")
            if payment == "2":
                insights.append("CashPayment")
            if payment == "2" and distance < 1:
                insights.append("SuspiciousVendorActivity")

            results.append({
                "vendorID": vendor,
                "tripDistance": distance,
                "passengerCount": passenger_count,
                "paymentType": payment,
                "insights": insights,
                "isInteresting": bool(insights),
                "summary": f"{len(insights)} flags: {', '.join(insights)}" if insights else "Trip normal"
            })

        return func.HttpResponse(
            body=json.dumps(results),
            status_code=200,
            mimetype="application/json"
        )

    except Exception as e:
        logging.error(f"Error processing trip data: {e}")
        return func.HttpResponse(f"Error: {str(e)}", status_code=400)
