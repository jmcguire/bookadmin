// useful functions

export function formattedDate(imp: ImportResponse): string {
	return new Date(imp.imported_on).toLocaleDateString();
}

export function getFinalFilename(file: string): string {
	const i = file.lastIndexOf("/");
	return file.slice(i + 1);
}

// listing support

export type PaginationResponse<T> = {
	items: T[];
	count: number;
};

// file responses

export type FileResponse = {
	file: string;
	provider: string;
	imp: ImportResponse | null;
	size: number;
};

// import responses

export type ImportResponse = {
	id: number;
	provider: string;
	imported_on: string;
	filename: string;
	is_processed: string;
	is_identified: string;
};

export type ImportDetailResponse = {
	id: number;
	provider: string;
	imported_on: string;
	filename: string;
	results: Record<string, number>;
	is_processed: string;
	is_identified: string;
	provenance_records: ProvenanceRecordSmallResponse[];
};

// provenance responses

export type ProvenanceRecordSmallResponse = {
	id: number;
	external_id: string;
};

export type ProvenanceRecordResponse = {
	id: number;
	record_type: string;
	external_id: string;
	revision: string;
	import_id: number;
	is_processed: boolean;
};

export type ProvenanceRecordDetailResponse = {
	id: number;
	data_format: string;
	unprocessed_data: string;
	record_type: string;
	external_id: string;
	revision: string;
	import_id: number;
	import_provider: string;
	import_filename: string;
	is_processed: boolean;
	processed_records: ProcessedRecordsSmallWithTypeResult[];
};

// processed responses

export type ProcessedRecordResponse = {
	id: number;
	type: string;
	record_title: string;
	provenance_record_id: number;
	is_identified: boolean;
};

export type ProcessedRecordDetailResponse = {
	id: number;
	record_title: string;
	data: Record<string, unknown>;
	provenance_record_id: number;
	provenance_external_id: string;
	import_id: number;
	identity_id: number | null;
	identity_name: string | null;
	identity_override: boolean | null;
};

export type ProcessedRecordsSmallResult = {
	id: number;
	record_title: string;
};

export type ProcessedRecordsSmallWithTypeResult = {
	id: number;
	record_title: string;
	type: string;
};

// catalog responses

export type CatalogAuthorResponse = {
	id: number;
	sort_name: string;
	birthday: string | null;
	birthyear: string | null;
	century_active: string | null;
	num_sources: number | null;
};

export type CatalogAuthorDetailResponse = {
	id: number;
	given_name: string | null;
	family_name: string;
	sort_name: string;
	print_name: string;
	birthday: string | null;
	birthyear: string | null;
	deathday: string | null;
	deathyear: string | null;
	century_active: string | null;
	bio: string | null;
	work_contributions: CatalogContributionResult[];
	edition_contributions: CatalogContributionResult[];
	processed_records: ProcessedRecordsSmallResult[];
	nationalities: string[];
};

export type CatalogContributionResult = {
	id: number;
	title: string;
	role: string;
};

export type CatalogWorkResponse = {
	id: number;
	title: string;
	first_published_date: string | null;
	first_published_year: number | null;
	first_published_century: number | null;
	num_sources: number | null;
};

export type CatalogWorkDetailResponse = {
	id: number;
	title: string;
	description: string | null;
	first_published_date: string | null;
	first_published_year: number | null;
	first_published_century: number | null;
	contributors: CatalogContributionResult[];
	processed_records: ProcessedRecordsSmallResult[];
	editions: CatalogEditionResponse[];
};

export type CatalogWorkSmallResponse = {
	id: number;
	title: string;
};

export type CatalogEditionResponse = {
	id: number;
	title: string;
	year_published: number | null;
	num_sources: number | null;
};

export type CatalogEditionDetailResponse = {
	id: number;
	title: string;
	subtitle: string;
	year_published: number | null;
	description: string | null;
	pages: number | null;
	contributors: CatalogContributionResult[];
	processed_records: ProcessedRecordsSmallResult[];
	work: CatalogWorkResponse | null;
	langs: string[];
};

export type CatalogEditionSmallResponse = {
	id: number;
	title: string;
};
