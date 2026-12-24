import { filesize } from "filesize";
import type { ReactNode } from "react";
import { useEffect, useState } from "react";
import { useParams } from "react-router";
import { RecordActions } from "@/components/record/RecordActions";
import { RecordField } from "@/components/record/RecordField";
import { RecordFieldStatus } from "@/components/record/RecordFieldStatus";
import { RecordLayout } from "@/components/record/RecordLayout";
import { RecordSection } from "@/components/record/RecordSection";
import { RelatedRecords } from "@/components/record/RelatedRecords";
import type { FileResponse } from "@/responses";

export function File() {
	const { provider, filename } = useParams();
	const [file, setFile] = useState<FileResponse>();
	const [refresh, setRefresh] = useState(0);

	useEffect(() => {
		fetch(`/pipeline/api/files/${provider}/${filename}`)
			.then((response) => response.json())
			.then((data) => setFile(data))
			.catch((error) => console.log(error));
	}, [provider, filename, refresh]);

	if (!file) {
		return <p>Loading...</p>;
	}

	let outputs: ReactNode | null = null;
	let actions: ReactNode | null = null;

	if (file.imp) {
		outputs = (
			<RelatedRecords
				title="Created records"
				records={[
					{
						id: file.imp.id,
						name: `import #${file.imp.id}`,
						type: "Import",
						href: `/imports/${encodeURIComponent(file.imp.id)}`,
					},
				]}
			/>
		);
	} else {
		actions = (
			<RecordActions
				actions={[
					{
						label: "Import",
						endpoint: `/pipeline/api/files/${provider}/${filename}:import`,
					},
				]}
				onSuccess={() => setRefresh((n) => n + 1)}
			/>
		);
	}

	return (
		<RecordLayout
			type="File"
			name={file.file}
			subtitle={file.provider}
			actions={actions}
			outputs={outputs}
		>
			<RecordSection title="File details">
				<RecordField label="File Name">{file.file}</RecordField>
				<RecordField label="Provider">{file.provider}</RecordField>
				<RecordField label="Size">
					{filesize(file.size, { round: 0 })}
				</RecordField>
				<RecordFieldStatus
					label="Import status"
					yes="Imported"
					no="Not imported"
					check={!!file.imp}
				/>
			</RecordSection>
		</RecordLayout>
	);
}
