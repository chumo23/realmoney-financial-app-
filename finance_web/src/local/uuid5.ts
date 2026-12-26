/** A fixed ID made from another ID and a text (RFC 9562, version 5), as Python's uuid.uuid5 does. */
const rotate = (x: number, n: number) => (x << n) | (x >>> (32 - n));

function sha1(data: Uint8Array): Uint8Array {
	const size = ((data.length + 8) >> 6) * 64 + 64;
	const padded = new Uint8Array(size);
	padded.set(data);
	padded[data.length] = 0x80;
	const view = new DataView(padded.buffer);
	view.setUint32(size - 4, data.length * 8);
	const h = [0x67452301, 0xefcdab89, 0x98badcfe, 0x10325476, 0xc3d2e1f0];
	const w = new Int32Array(80);
	for (let at = 0; at < size; at += 64) {
		for (let i = 0; i < 80; i++)
			w[i] =
				i < 16
					? view.getInt32(at + i * 4)
					: rotate(w[i - 3] ^ w[i - 8] ^ w[i - 14] ^ w[i - 16], 1);
		let [a, b, c, d, e] = h;
		for (let i = 0; i < 80; i++) {
			const [f, k] =
				i < 20
					? [(b & c) | (~b & d), 0x5a827999]
					: i < 40
						? [b ^ c ^ d, 0x6ed9eba1]
						: i < 60
							? [(b & c) | (b & d) | (c & d), 0x8f1bbcdc]
							: [b ^ c ^ d, 0xca62c1d6];
			const t = (rotate(a, 5) + f + e + k + w[i]) | 0;
			e = d;
			d = c;
			c = rotate(b, 30);
			b = a;
			a = t;
		}
		for (const [i, x] of [a, b, c, d, e].entries()) h[i] = (h[i] + x) | 0;
	}
	const out = new DataView(new ArrayBuffer(20));
	for (const [i, x] of h.entries()) out.setInt32(i * 4, x);
	return new Uint8Array(out.buffer);
}

const known = new Map<string, string>();

export function uuid5(space: string, name: string): string {
	const key = `${space} ${name}`;
	let id = known.get(key);
	if (!id) {
		const hex = space.replaceAll("-", "").match(/../g) ?? [];
		const bytes = sha1(
			new Uint8Array([
				...hex.map((x) => Number.parseInt(x, 16)),
				...new TextEncoder().encode(name),
			]),
		).slice(0, 16);
		bytes[6] = (bytes[6] & 0x0f) | 0x50;
		bytes[8] = (bytes[8] & 0x3f) | 0x80;
		id = [...bytes]
			.map((b) => b.toString(16).padStart(2, "0"))
			.join("")
			.replace(/^(.{8})(.{4})(.{4})(.{4})/, "$1-$2-$3-$4-");
		known.set(key, id);
	}
	return id;
}
