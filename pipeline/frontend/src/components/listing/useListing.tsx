import { useEffect, useState } from "react";
import { useSearchParams } from "react-router";
import type { PaginationResponse } from "@/responses";

export function useListing<T>(endpoint: string) {
	const [params, setParams] = useSearchParams();
	const limit = Number(params.get("limit") ?? 10);
	const offset = Number(params.get("offset") ?? 0);
	const sort = params.get("sort") ?? "-id";

	const [data, setData] = useState<PaginationResponse<T>>({
		items: [],
		count: 0,
	});

	const [loading, setLoading] = useState(true);
	const [error, setError] = useState<string>();

	const catalogType = params.has("catalog_id")
		? params.get("catalog_type")
		: null;
	const scopedType =
		endpoint === "/pipeline/api/processed" &&
		["author", "work", "edition"].includes(catalogType ?? "")
			? catalogType
			: null;
	const typeConflict = Boolean(
		scopedType && params.get("type") && params.get("type") !== scopedType,
	);
	const query = new URLSearchParams(params);
	// The current API filters record type through `type`; keep catalog_type in the page URL as relationship context.
	if (scopedType) query.set("type", scopedType);
	query.set("limit", String(limit));
	query.set("offset", String(offset));
	query.set("sort", sort);

	const url = `${endpoint}?${query.toString()}`;

	useEffect(() => {
		const controller = new AbortController();

		setLoading(true);
		setError(undefined);
		// A normal type filter cannot widen or change the relationship's record type.
		if (typeConflict) {
			setData({ items: [], count: 0 });
			setLoading(false);
			return;
		}

		fetch(url, { signal: controller.signal })
			.then((response) => {
				if (!response.ok) throw new Error("Request failed");
				return response.json();
			})
			.then((data) => {
				if (!controller.signal.aborted) setData(data);
			})
			.catch(() => {
				if (!controller.signal.aborted) setError("Unable to load records.");
			})
			.finally(() => {
				if (!controller.signal.aborted) setLoading(false);
			});

		return () => controller.abort();
	}, [url, typeConflict]);

	function setPagination(limit: number, offset: number) {
		const next = new URLSearchParams(params);
		next.set("limit", String(limit));
		next.set("offset", String(offset));
		setParams(next);
	}

	function setSorting(sortKey: string) {
		const next = new URLSearchParams(params);
		next.set("sort", sort === sortKey ? `-${sortKey}` : sortKey);
		next.set("offset", "0");
		setParams(next);
	}

	function setFilters(filters: Record<string, string>) {
		const next = new URLSearchParams(params);

		for (const [key, value] of Object.entries(filters)) {
			if (value.trim()) {
				next.set(key, value.trim());
			} else {
				next.delete(key);
			}
		}

		next.set("offset", "0");
		setParams(next);
	}

	return {
		data,
		loading,
		error,
		limit,
		offset,
		setPagination,
		sort,
		setSorting,
		params,
		setFilters,
	};
}
