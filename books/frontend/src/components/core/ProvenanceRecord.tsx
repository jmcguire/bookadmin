import { useEffect, useState } from "react";
import { useParams } from "react-router";
import { RecordField } from "@/components/record/RecordField";
import { RecordFieldCode } from "@/components/record/RecordFieldCode";
import { RecordFieldStatus } from "@/components/record/RecordFieldStatus";
import { RecordLayout } from "@/components/record/RecordLayout";
import { RecordSection } from "@/components/record/RecordSection";
import { RelatedRecords } from "@/components/record/RelatedRecords";
import { Button } from "@/components/ui/button";
import type { ProvenanceRecordDetailResponse } from "@/responses";

export function ProvenanceRecord() {
	const { id } = useParams();
	const [record, setRecord] = useState<ProvenanceRecordDetailResponse>();

	useEffect(() => {
		fetch(`/books/api/provenance/${id}`)
			.then((response) => response.json())
			.then((data) => setRecord(data))
			.catch((error) => console.log(error));
	}, [id]);

	if (!record) {
		return <p>Loading...</p>;
	}

	const inputs = <RelatedRecords title="← Import" records={[]} />;
	const outputs = <RelatedRecords title="Processed →" records={[]} />;

	const actions = <Button>Process Record</Button>;

	return (
		<RecordLayout
			type="Provenance Record"
			name={`Provenance #${record.id}`}
			subtitle={null}
			actions={actions}
			inputs={inputs}
			outputs={outputs}
		>
			<RecordSection title="Provenance Details">
				<RecordField label="ID">{record.id}</RecordField>
				<RecordField label="External ID">{record.external_id}</RecordField>
				<RecordField label="Revision">{record.revision}</RecordField>
				<RecordField label="Record Type">{record.record_type}</RecordField>
				<RecordFieldStatus
					label="Process status"
					yes="Processed"
					no="Not processed"
					check={!!record.is_processed}
				/>
			</RecordSection>
			<RecordSection title="Data">
				<RecordField label="Format">{record.data_format}</RecordField>
				<RecordFieldCode
					label="Unprocessed Data"
					value={JSON.parse(record.unprocessed_data)}
				/>
			</RecordSection>
			<RecordSection title="Import details">
				<RecordField label="Import ID">{record.import_id}</RecordField>
				<RecordField label="Import Provider">
					{record.import_provider}
				</RecordField>
				<RecordField label="Import File">{record.import_filename}</RecordField>
			</RecordSection>
		</RecordLayout>
	);
}
