import "dotenv/config";
import express from "express";
import rateLimit from "express-rate-limit";
import { GoogleGenAI } from "@google/genai";

const MODEL = process.env.GEMINI_MODEL || "gemini-3.8-flash";
const MAX_MESSAGE_LENGTH = 2000;
const SYSTEM_INSTRUCTION =
  "You are MiniGPT, a friendly and concise assistant. Keep answers clear and helpful.";

if (!process.env.GEMINI_API_KEY) {
  console.warn("Warning: GEMINI_API_KEY is not set. Add it to .env before chatting.");
}

const ai = new GoogleGenAI({});
const app = express();
app.use(express.json({ limit: "20kb" }));
app.use(express.static("public"));

const limiter = rateLimit({
  windowMs: 60 * 1000,
  limit: 20, // 20 messages per minute per IP
  standardHeaders: true,
  legacyHeaders: false,
  message: { error: "Too many messages. Please wait a minute." },
});

app.post("/api/chat", limiter, async (req, res) => {
  const { message, previousId } = req.body ?? {};

  if (typeof message !== "string" || !message.trim()) {
    return res.status(400).json({ error: "Message is required." });
  }
  if (message.length > MAX_MESSAGE_LENGTH) {
    return res
      .status(400)
      .json({ error: `Message too long (max ${MAX_MESSAGE_LENGTH} characters).` });
  }

  try {
    const result = await ai.interactions.create({
      model: MODEL,
      input: message,
      system_instruction: SYSTEM_INSTRUCTION,
      ...(typeof previousId === "string" && previousId && { previous_interaction_id: previousId }),
    });
    res.json({ reply: result.output_text, id: result.id });
  } catch (err) {
    console.error("Gemini error:", err.status ?? "", err.message);
    res.status(500).json({ error: "Something went wrong" });
  }
});

const port = process.env.PORT || 3000;
app.listen(port, () => console.log(`http://localhost:${port}`));
