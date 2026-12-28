/**
 * Draws a QR code (ISO/IEC 18004), so that no package is needed for one picture.
 * Always version 5 with the lowest error correction: 37 squares a side, up to 106 bytes.
 */
const SIZE = 37;
const DATA = 108;
const CHECK = 26;

function multiply(x: number, y: number): number {
	let z = 0;
	for (let i = 7; i >= 0; i--) {
		z = (z << 1) ^ ((z >>> 7) * 0x11d);
		z ^= ((y >>> i) & 1) * x;
	}
	return z;
}

function correction(data: number[]): number[] {
	const divisor = new Array<number>(CHECK).fill(0);
	divisor[CHECK - 1] = 1;
	let root = 1;
	for (let i = 0; i < CHECK; i++) {
		for (let j = 0; j < CHECK; j++) {
			divisor[j] = multiply(divisor[j], root);
			if (j + 1 < CHECK) divisor[j] ^= divisor[j + 1];
		}
		root = multiply(root, 2);
	}
	const rest = new Array<number>(CHECK).fill(0);
	for (const byte of data) {
		const factor = byte ^ (rest.shift() as number);
		rest.push(0);
		for (const [i, d] of divisor.entries()) rest[i] ^= multiply(d, factor);
	}
	return rest;
}

/** The squares, row by row. True is dark. */
export function qr(text: string): boolean[][] {
	const bytes = [...new TextEncoder().encode(text)];
	if (bytes.length > DATA - 2) throw new Error("too long for this code");
	const bits: number[] = [];
	const put = (value: number, count: number) => {
		for (let i = count - 1; i >= 0; i--) bits.push((value >>> i) & 1);
	};
	put(4, 4); // plain bytes
	put(bytes.length, 8);
	for (const b of bytes) put(b, 8);
	put(0, 4);
	const words: number[] = [];
	for (let i = 0; i < bits.length; i += 8)
		words.push(Number.parseInt(bits.slice(i, i + 8).join(""), 2));
	for (let pad = 0xec; words.length < DATA; pad ^= 0xec ^ 0x11) words.push(pad);
	const all = [...words, ...correction(words)];

	const dark = Array.from({ length: SIZE }, () =>
		new Array<boolean>(SIZE).fill(false),
	);
	const fixed = Array.from({ length: SIZE }, () =>
		new Array<boolean>(SIZE).fill(false),
	);
	const set = (x: number, y: number, on: boolean) => {
		if (x < 0 || y < 0 || x >= SIZE || y >= SIZE) return;
		dark[y][x] = on;
		fixed[y][x] = true;
	};
	for (let i = 0; i < SIZE; i++) {
		set(6, i, i % 2 === 0);
		set(i, 6, i % 2 === 0);
	}
	const ring = (cx: number, cy: number, reach: number, light: number[]) => {
		for (let dy = -reach; dy <= reach; dy++)
			for (let dx = -reach; dx <= reach; dx++)
				set(
					cx + dx,
					cy + dy,
					!light.includes(Math.max(Math.abs(dx), Math.abs(dy))),
				);
	};
	for (const [x, y] of [
		[3, 3],
		[SIZE - 4, 3],
		[3, SIZE - 4],
	])
		ring(x, y, 4, [2, 4]);
	ring(30, 30, 2, [1]);

	// How the code is made: lowest correction, mask 0
	let rest = 1 << 3;
	for (let i = 0; i < 10; i++) rest = (rest << 1) ^ ((rest >>> 9) * 0x537);
	const format = (((1 << 3) << 10) | rest) ^ 0x5412;
	const bit = (i: number) => ((format >>> i) & 1) === 1;
	for (let i = 0; i <= 5; i++) set(8, i, bit(i));
	set(8, 7, bit(6));
	set(8, 8, bit(7));
	set(7, 8, bit(8));
	for (let i = 9; i < 15; i++) set(14 - i, 8, bit(i));
	for (let i = 0; i < 8; i++) set(SIZE - 1 - i, 8, bit(i));
	for (let i = 8; i < 15; i++) set(8, SIZE - 15 + i, bit(i));
	set(8, SIZE - 8, true);

	let at = 0;
	for (let right = SIZE - 1; right >= 1; right -= 2) {
		if (right === 6) right = 5;
		for (let step = 0; step < SIZE; step++)
			for (const x of [right, right - 1]) {
				const y = ((right + 1) & 2) === 0 ? SIZE - 1 - step : step;
				if (fixed[y][x]) continue;
				const on =
					at < all.length * 8 && ((all[at >>> 3] >>> (7 - (at & 7))) & 1) === 1;
				at++;
				dark[y][x] = on !== ((x + y) % 2 === 0);
			}
	}
	return dark;
}
