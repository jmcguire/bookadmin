// useful functions

export function formattedDate(imp: ImportResponse): string {
	return new Date(imp.imported_on).toLocaleDateString();
}

export function finalFilename(imp: ImportResponse): string {
	const i = imp.filename.lastIndexOf("/");
	return imp.filename.slice(i + 1);
}

// file responses

export type FilesResponse = {
	files: FileResponse[];
};

export type FileResponse = {
	file: string;
	provider: string;
	imp: ImportResponse | null;
	size: number;
};

// import responses

export type ImportsResponse = {
	imports: ImportResponse[];
};

export type ImportResponse = {
	id: number;
	provider: string;
	imported_on: string;
	filename: string;
	results: string;
	is_processed: boolean;
	is_identified: boolean;
};

// provenance responses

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
};

// processed responses

export type ProcessedRecordResponse = {
	id: number;
	type: string;
	record_title: string;
	provenance_record_id: number;
	identity: boolean;
};

export type ProcessedRecordDetailResponse = {
	id: number;
	record_title: string;
	data: Record<string, unknown>;
	provenance_record_id: number;
	import_id: number;
	identity_id: number | null;
	identity_name: string | null;
	identity_override: boolean | null;
};

export type ProcessedRecordsSmallResult = {
	id: number;
	record_title: string;
};

// catalog responses

export type CatalogAuthorResponse = {
	id: number;
	sort_name: string;
	birthday: string | null;
	birthyear: string | null;
	century_active: string | null;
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
};

export type CatalogWorkSmallResponse = {
	id: number;
	title: string;
};

export type CatalogEditionResponse = {
	id: number;
	title: string;
	year_published: number | null;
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
};

export type CatalogEditionSmallResponse = {
	id: number;
	title: string;
};
