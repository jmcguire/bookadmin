import { useEffect, useState } from "react";
import { Link, useParams } from "react-router";
import { RecordActions } from "@/components/record/RecordActions";
import { RecordField } from "@/components/record/RecordField";
import { RecordFieldCode } from "@/components/record/RecordFieldCode";
import { RecordFieldStatus } from "@/components/record/RecordFieldStatus";
import { RecordLayout } from "@/components/record/RecordLayout";
import { RecordSection } from "@/components/record/RecordSection";
import { RelatedRecords } from "@/components/record/RelatedRecords";
import type { ProcessedRecordDetailResponse } from "@/responses";

export function ProcessedRecord() {
	const { type, id } = useParams();
	const [record, setRecord] = useState<ProcessedRecordDetailResponse>();
	const [refresh, setRefresh] = useState(0);

	useEffect(() => {
		fetch(`/pipeline/api/processed/${type}/${id}`)
			.then((response) => response.json())
			.then((data) => setRecord(data))
			.catch((error) => console.log(error));
	}, [type, id, refresh]);

	if (!record) {
		return <p>Loading...</p>;
	}

	const inputs = (
		<RelatedRecords
			title="Source records"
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
			title="Created records"
			records={[
				{
					id: record.identity_id,
					name:
						record.identity_name ?? `Catalog ${type} #${record.identity_id}`,
					type: `Catalog ${type}`,
					href: `/catalog/${type}s/${record.identity_id}`,
				},
			]}
		/>
	) : (
		<RelatedRecords title="Created records" records={[]} />
	);

	const actions = (
		<RecordActions
			actions={[
				{
					label: "Identify Record",
					endpoint: `/pipeline/api/processed/${type}/${id}:identify`,
				},
			]}
			onSuccess={() => setRefresh((n) => n + 1)}
		/>
	);

	return (
		<RecordLayout
			type={`Processed ${type}`}
			name={record.record_title}
			id={record.id}
			subtitle={null}
			actions={actions}
			inputs={inputs}
			outputs={outputs}
		>
			<RecordSection title="Details">
				<RecordField label="ID">{record.id}</RecordField>
				<RecordField label="Record Type">{type}</RecordField>
			</RecordSection>
			<RecordSection title="Identity mapping">
				<RecordFieldStatus
					label="Identity status"
					yes="Identified"
					no="Not identified"
					check={!!record.identity_id}
				/>
				<RecordField label="Catalog record">
					{record.identity_id != null ? (
						<Link to={`/catalog/${type}s/${record.identity_id}`}>
							{record.identity_name ?? `#${record.identity_id}`}
						</Link>
					) : null}
				</RecordField>
				<RecordField label="Override">
					{record.identity_override == null
						? null
						: record.identity_override
							? "Yes"
							: "No"}
				</RecordField>
			</RecordSection>
			<RecordSection title="Data">
				<RecordFieldCode label="Data" value={record.data} />
			</RecordSection>
		</RecordLayout>
	);
}
