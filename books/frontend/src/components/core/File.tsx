import { filesize } from "filesize";
import { useEffect, useState } from "react";
import { useParams } from "react-router";
import { RecordField } from "@/components/record/RecordField";
import { RecordFieldStatus } from "@/components/record/RecordFieldStatus";
import { RecordLayout } from "@/components/record/RecordLayout";
import { RecordSection } from "@/components/record/RecordSection";
import type { RelatedRecord } from "@/components/record/RelatedRecords";
import { RelatedRecords } from "@/components/record/RelatedRecords";
import { Button } from "@/components/ui/button";
import type { FileResponse } from "@/responses";

export function File() {
	const { provider, filename } = useParams();
	const [file, setFile] = useState<FileResponse>();

	useEffect(() => {
		fetch(`/books/api/files/${provider}/${filename}`)
			.then((response) => response.json())
			.then((data) => setFile(data))
			.catch((error) => console.log(error));
	}, [provider, filename]);

	if (!file) {
		return <p>Loading...</p>;
	}

	let outputs;
	let actions;
	if (file.imp) {
		const imp: RelatedRecord = {
			id: file.imp.id,
			name: `import #${file.imp.id}`,
			type: "Import",
			href: `/imports/${encodeURIComponent(file.imp.id)}`,
		};
		outputs = <RelatedRecords title="Imports →" records={[imp]} />;
	} else {
		actions = <Button>Import File</Button>;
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
