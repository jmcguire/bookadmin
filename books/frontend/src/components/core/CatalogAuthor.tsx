import { useEffect, useState } from "react";
import { useParams } from "react-router";
import { RecordContributors } from "@/components/record/RecordContributors";
import { RecordField } from "@/components/record/RecordField";
import { RecordLayout } from "@/components/record/RecordLayout";
import { RecordSection } from "@/components/record/RecordSection";
import { RelatedRecords } from "@/components/record/RelatedRecords";

import type { CatalogAuthorDetailResponse } from "@/responses";

export function CatalogAuthor() {
	const { id } = useParams();
	const [record, setRecord] = useState<CatalogAuthorDetailResponse>();

	useEffect(() => {
		fetch(`/books/api/catalog/authors/${id}`)
			.then((response) => response.json())
			.then((data) => setRecord(data))
			.catch((error) => console.log(error));
	}, [id]);

	if (!record) {
		return <p>Loading...</p>;
	}

	const inputs = (
		<RelatedRecords
			title="← Processed"
			records={record.processed_records.map((processed) => ({
				id: processed.id,
				name: processed.record_title,
				href: `/processed/edition/${processed.id}`,
				type: "Processed Edition",
			}))}
		/>
	);
	const outputs = null;
	const actions = null;

	return (
		<RecordLayout
			type="Catalog Author"
			name={record.print_name}
			subtitle={null}
			actions={actions}
			inputs={inputs}
			outputs={outputs}
		>
			<RecordSection title="Details">
				<RecordField label="ID">{record.id}</RecordField>
				<RecordField label="Given Name">{record.given_name}</RecordField>
				<RecordField label="Family Name">{record.family_name}</RecordField>
				<RecordField label="Sort Name">{record.sort_name}</RecordField>
				<RecordField label="Print Name">{record.print_name}</RecordField>
				<RecordField label="Birthday">{record.birthday}</RecordField>
				<RecordField label="Birth Year">{record.birthyear}</RecordField>
				<RecordField label="Deathday">{record.deathday}</RecordField>
				<RecordField label="Death Year">{record.deathyear}</RecordField>
				<RecordField label="Century Active">
					{record.century_active}
				</RecordField>
				<RecordField label="Bio">{record.bio}</RecordField>

				<RecordContributors
					contributors={record.work_contributions}
					label="Works"
					type="works"
				/>
				<RecordContributors
					contributors={record.edition_contributions}
					label="Editions"
					type="editions"
				/>
			</RecordSection>
		</RecordLayout>
	);
}
