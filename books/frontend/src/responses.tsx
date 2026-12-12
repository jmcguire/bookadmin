export type FilesResponse = {
	files: FileResponse[];
};

export type FileResponse = {
	file: string;
	provider: string;
	imp: ImportResponse | null;
	size: number;
};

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

export function formattedDate(imp: ImportResponse): string {
	return new Date(imp.imported_on).toLocaleDateString();
}

export function finalFilename(imp: ImportResponse): string {
	const i = imp.filename.lastIndexOf("/");
	return imp.filename.slice(i + 1);
}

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
