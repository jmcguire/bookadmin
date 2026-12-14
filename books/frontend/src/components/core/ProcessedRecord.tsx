import { useEffect, useState } from "react";
import { useParams } from "react-router";
import { RecordField } from "@/components/record/RecordField";
import { RecordFieldCode } from "@/components/record/RecordFieldCode";
import { RecordFieldStatus } from "@/components/record/RecordFieldStatus";
import { RecordLayout } from "@/components/record/RecordLayout";
import { RecordSection } from "@/components/record/RecordSection";
import { RelatedRecords } from "@/components/record/RelatedRecords";
import { Button } from "@/components/ui/button";
import type { ProcessedRecordDetailResponse } from "@/responses";

export function ProcessedRecord() {
	const { type, id } = useParams();
	const [record, setRecord] = useState<ProcessedRecordDetailResponse>();

	useEffect(() => {
		fetch(`/books/api/processed/${type}/${id}`)
			.then((response) => response.json())
			.then((data) => setRecord(data))
			.catch((error) => console.log(error));
	}, [type, id]);

	if (!record) {
		return <p>Loading...</p>;
	}

	const inputs = <RelatedRecords title="← Provenance" records={[]} />;
	const outputs = <RelatedRecords title="Catalog →" records={[]} />;

	const actions = <Button>Identify Record</Button>;

	return (
		<RecordLayout
			type="Processed Record"
			name={`Processed ${type} #${record.id}`}
			subtitle={null}
			actions={actions}
			inputs={inputs}
			outputs={outputs}
		>
			<RecordSection title="Provenance Details">
				<RecordField label="ID">{record.id}</RecordField>
				<RecordField label="Record Type">{type}</RecordField>
			</RecordSection>
			<RecordSection title="Data">
				<RecordFieldCode label="Data" value={record.data} />
			</RecordSection>
			<RecordSection title="Identity">
				<RecordFieldStatus
					label="Identity status"
					yes="Identified"
					no="Not identified"
					check={!!record.identity_id}
				/>
				{!!record.identity_id && (
					<>
						<RecordField label={`${type} ID`}>{record.identity_id}</RecordField>
						<RecordField label="Name">{record.identity_name}</RecordField>
						<RecordField label="Override">
							{record.identity_override ? "Yes" : "No"}
						</RecordField>
					</>
				)}
			</RecordSection>
		</RecordLayout>
	);
}
