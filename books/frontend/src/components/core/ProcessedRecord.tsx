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

	const inputs = (
		<RelatedRecords
			title="← Provenance"
			records={[
				{
					id: record.provenance_record_id,
					name: record.provenance_external_id,
					type: "Provenance",
					href: `/provenance/${record.provenance_record_id}`,
				},
			]}
		/>
	);

	const outputs = record.identity_id ? (
		<RelatedRecords
			title="Catalog →"
			records={[
				{
					id: record.identity_id,
					name: record.identity_name,
					type: type,
					href: `/catalog/${type}s/${record.identity_id}`,
				},
			]}
		/>
	) : (
		<RelatedRecords title="Catalog →" records={[]} />
	);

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
			<RecordSection title="Details">
				<RecordField label="ID">{record.id}</RecordField>
				<RecordField label="Record Type">{type}</RecordField>
				<RecordFieldStatus
					label="Identity status"
					yes="Identified"
					no="Not identified"
					check={!!record.identity_id}
				/>
			</RecordSection>
			<RecordSection title="Data">
				<RecordFieldCode label="Data" value={record.data} />
			</RecordSection>
		</RecordLayout>
	);
}
