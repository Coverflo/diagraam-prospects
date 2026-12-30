import { queryOptions, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { createFileRoute } from "@tanstack/react-router";

import { listProspects, updateProspectStatus } from "@/api/generated/sdk.gen";
import type { ProspectStatus } from "@/api/generated/types.gen";
import { unwrap } from "@/api/unwrap";

const prospectsQuery = queryOptions({
  queryKey: ["prospects"],
  queryFn: () => unwrap(listProspects({ throwOnError: true })),
});

const statusLabels: Record<ProspectStatus, string> = {
  pending: "Nouveau",
  valid: "Valide",
  review: "À vérifier",
};

const ProspectsPage = () => {
  const queryClient = useQueryClient();
  const { data: prospects = [], isPending, error, refetch } = useQuery(prospectsQuery);
  const updateStatus = useMutation({
    mutationFn: ({ id, status }: { id: string; status: ProspectStatus }) =>
      unwrap(
        updateProspectStatus({
          path: { prospect_id: id },
          body: { status },
          throwOnError: true,
        }),
      ),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["prospects"] }),
  });

  return (
    <main className="mx-auto flex min-h-full w-full max-w-6xl flex-col gap-6 p-8">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-sm text-slate-500">Diagraam</p>
          <h1 className="text-3xl font-semibold">Prospects</h1>
          <p className="mt-1 text-slate-600">Organisateurs d’événements en France</p>
        </div>
        <button
          type="button"
          className="rounded-md border border-slate-300 px-4 py-2 text-sm font-medium hover:bg-slate-50"
          onClick={() => refetch()}
          disabled={isPending}
        >
          Actualiser
        </button>
      </header>

      {isPending ? <p>Chargement des prospects…</p> : null}
      {error ? <p className="text-red-600">{error.message}</p> : null}
      {updateStatus.error ? <p className="text-red-600">{updateStatus.error.message}</p> : null}

      {!isPending && !error && prospects.length === 0 ? (
        <p className="rounded-md border border-dashed border-slate-300 p-8 text-center text-slate-600">
          Aucun prospect pour le moment.
        </p>
      ) : null}

      {prospects.length > 0 ? (
        <div className="overflow-x-auto rounded-md border border-slate-200">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-slate-600">
              <tr>
                <th className="px-4 py-3 font-medium">Nom</th>
                <th className="px-4 py-3 font-medium">Entreprise</th>
                <th className="px-4 py-3 font-medium">E-mail</th>
                <th className="px-4 py-3 font-medium">Source</th>
                <th className="px-4 py-3 font-medium">Statut</th>
                <th className="px-4 py-3 font-medium">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {prospects.map((prospect) => (
                <tr key={prospect.id}>
                  <td className="px-4 py-3 font-medium">{prospect.name}</td>
                  <td className="px-4 py-3">{prospect.company}</td>
                  <td className="px-4 py-3">{prospect.email}</td>
                  <td className="px-4 py-3">
                    <a
                      href={prospect.source_url}
                      target="_blank"
                      rel="noreferrer"
                      className="text-blue-600 underline"
                    >
                      Voir la source
                    </a>
                  </td>
                  <td className="px-4 py-3">{statusLabels[prospect.status]}</td>
                  <td className="px-4 py-3">
                    <div className="flex gap-2">
                      <button
                        type="button"
                        className="rounded border border-slate-300 px-2 py-1 text-xs hover:bg-slate-50 disabled:opacity-50"
                        disabled={updateStatus.isPending || prospect.status === "valid"}
                        onClick={() => updateStatus.mutate({ id: prospect.id, status: "valid" })}
                      >
                        Valider
                      </button>
                      <button
                        type="button"
                        className="rounded border border-slate-300 px-2 py-1 text-xs hover:bg-slate-50 disabled:opacity-50"
                        disabled={updateStatus.isPending || prospect.status === "review"}
                        onClick={() => updateStatus.mutate({ id: prospect.id, status: "review" })}
                      >
                        À vérifier
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}
    </main>
  );
};

export const Route = createFileRoute("/")({
  component: ProspectsPage,
});
