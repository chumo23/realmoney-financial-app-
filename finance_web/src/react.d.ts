// Just the parts of React this app uses. @types/react is not on the approved package list.
declare module "react" {
	export type ReactNode =
		| JSX.Element
		| string
		| number
		| boolean
		| null
		| undefined
		| ReactNode[];
	export function useState<T>(
		initial: T | (() => T),
	): [T, (next: T | ((old: T) => T)) => void];
	export function useEffect(
		run: () => void | (() => void),
		deps: unknown[],
	): void;
	export function useRef<T>(initial: T | null): { current: T | null };
	export const Fragment: (props: { children?: unknown }) => JSX.Element;
	export function useId(): string;
	export function useCallback<T>(fn: T, deps: unknown[]): T;
	export namespace JSX {
		type Element = { readonly __element: never };
		interface ElementChildrenAttribute {
			children: unknown;
		}
		interface IntrinsicAttributes {
			key?: string | number;
		}
		interface IntrinsicElements {
			// biome-ignore lint/suspicious/noExplicitAny: standard HTML attributes, unchecked here
			[name: string]: any;
		}
	}
}
declare module "react/jsx-runtime" {
	export { JSX } from "react";
	export const jsx: unknown;
	export const jsxs: unknown;
	export const Fragment: (props: {
		children?: unknown;
	}) => import("react").JSX.Element;
}
declare module "react-dom/client" {
	export function createRoot(node: Element): { render(node: unknown): void };
}
declare module "*.css";
