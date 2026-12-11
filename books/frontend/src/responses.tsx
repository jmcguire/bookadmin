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
};

export function formattedDate(imp: ImportResponse): string {
	return new Date(imp.imported_on).toLocaleDateString();
}

export function finalFilename(imp: ImportResponse): string {
	const i = imp.filename.lastIndexOf("/");
	return imp.filename.slice(i + 1);
}

export type ProvenanceRecordsResponse = {
	imports: ProvenanceRecordResponse[];
};

export type ProvenanceRecordResponse = {
	id: number;
	data_format: string;
	unprocessed_data: string;
	record_type: string;
	external_id: string;
	revision: string;
};
