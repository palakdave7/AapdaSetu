# Twilio setup

1. Create a Twilio account and Voice-enabled application.
2. Create API Key SID and secret.
3. Create a TwiML Application with Voice URL `https://<public-backend>/api/twilio/voice`.
4. Set `PUBLIC_BASE_URL` to the public HTTPS backend URL and enable WSS routing for `/ws/conversation-relay`.
5. Set `TWILIO_ACCOUNT_SID`, `TWILIO_API_KEY_SID`, `TWILIO_API_KEY_SECRET`, `TWILIO_AUTH_TOKEN`, and `TWILIO_TWIML_APP_SID`.
6. Set `ENABLE_TWILIO=true`, then open `/call`.

Browser calling requires HTTPS for deployed environments and microphone permission. Twilio signature validation is mandatory when Twilio is enabled.
