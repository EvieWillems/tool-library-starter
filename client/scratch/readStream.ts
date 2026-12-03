// client/scratch/readStream.ts
// Start the playground server first (in another terminal), then run from the
// client folder: npx tsx scratch/readStream.ts
// This is the same code a browser runs: Node's fetch follows the same standard.
const readStream = async () => {
  const controller = new AbortController();
  setTimeout(() => controller.abort(), 1000); // the user presses Stop after 1 second
  const response = await fetch("http://localhost:4000", {
    signal: controller.signal,
  });

  const started = Date.now();
  if (!response.body) throw new Error("The response has no body to read.");

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let received = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    const text = decoder.decode(value, { stream: true });
    received += text;
    console.log(
      `${Date.now() - started}ms  +${JSON.stringify(text)}  (${value.length} bytes)`,
    );
  }

  console.log("Stream closed. Full text:", received);
};

try {
  await readStream();
} catch (err: unknown) {
  if (!(err instanceof Error)) throw err;
  console.log("Reading failed:", err.name, err.message);
}
