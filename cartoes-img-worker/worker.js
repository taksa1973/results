// Генерация картинок для карточек (syferpu.top/portu) через Workers AI.
// Бесплатно в пределах 10 000 нейронов в день. Доступ — только с заголовком x-key.
//   POST {prompt, width?, height?, model?} → {image: base64 jpeg}
const MODELS = {
  klein: "@cf/black-forest-labs/flux-2-klein-4b",
  schnell: "@cf/black-forest-labs/flux-1-schnell",
};

export default {
  async fetch(req, env) {
    if (req.method !== "POST") return new Response("POST only", { status: 405 });
    if (req.headers.get("x-key") !== env.KEY) return new Response("forbidden", { status: 403 });
    const { prompt, width = 1024, height = 768, model = "klein", steps } = await req.json();
    if (!prompt) return Response.json({ error: "no prompt" }, { status: 400 });
    try {
      let out;
      if (model === "schnell") {
        out = await env.AI.run(MODELS.schnell, { prompt, steps: steps || 8 });
      } else {
        const form = new FormData();
        form.append("prompt", prompt);
        form.append("width", String(width));
        form.append("height", String(height));
        const r = new Response(form);
        out = await env.AI.run(MODELS.klein, {
          multipart: { body: r.body, contentType: r.headers.get("content-type") },
        });
      }
      return Response.json({ image: out.image });
    } catch (e) {
      return Response.json({ error: String(e && e.message || e) }, { status: 502 });
    }
  },
};
