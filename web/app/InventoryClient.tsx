"use client";

import { useState, useMemo } from "react";

type Card = {
  id: number;
  name_en: string;
  name_pt: string | null;
  edition: string;
  is_foil: number;
  language: string;
  condition: string;
  quantity: number;
  price: number;
  image_url: string | null;
};

type InventoryClientProps = {
  initialItems: Card[];
  totalItems: number;
};

export default function InventoryClient({ initialItems, totalItems }: InventoryClientProps) {
  const [searchQuery, setSearchQuery] = useState("");
  const [view, setView] = useState<"card" | "table">("card");

  // Sorting state
  const [sortBy, setSortBy] = useState<keyof Card>("name_en");
  const [sortOrder, setSortOrder] = useState<"asc" | "desc">("asc");

  // Pagination state
  const [page, setPage] = useState(1);
  const itemsPerPage = 20;

  const normalizeString = (str: string) => {
    return str
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase();
  };

  const filteredAndSortedItems = useMemo(() => {
    let items = initialItems;

    if (searchQuery) {
      const normalizedQuery = normalizeString(searchQuery);
      items = items.filter(
        (item) =>
          normalizeString(item.name_en).includes(normalizedQuery) ||
          (item.name_pt && normalizeString(item.name_pt).includes(normalizedQuery))
      );
    }

    items = [...items].sort((a, b) => {
      const aVal = a[sortBy];
      const bVal = b[sortBy];

      if (aVal === null || aVal === undefined) return sortOrder === "asc" ? 1 : -1;
      if (bVal === null || bVal === undefined) return sortOrder === "asc" ? -1 : 1;

      if (aVal < bVal) return sortOrder === "asc" ? -1 : 1;
      if (aVal > bVal) return sortOrder === "asc" ? 1 : -1;
      return 0;
    });

    return items;
  }, [searchQuery, initialItems, sortBy, sortOrder]);

  // Pagination calculations
  const totalPages = Math.max(1, Math.ceil(filteredAndSortedItems.length / itemsPerPage));
  // Ensure current page is valid when filtering changes
  const currentPage = Math.min(page, totalPages);

  const paginatedItems = useMemo(() => {
    const start = (currentPage - 1) * itemsPerPage;
    return filteredAndSortedItems.slice(start, start + itemsPerPage);
  }, [filteredAndSortedItems, currentPage]);

  const toggleSort = (field: keyof Card) => {
    if (sortBy === field) {
      setSortOrder(sortOrder === "asc" ? "desc" : "asc");
    } else {
      setSortBy(field);
      setSortOrder("asc");
    }
    setPage(1);
  };

  return (
    <div className="max-w-full mx-auto px-4 py-8 sm:px-6 lg:px-8 h-screen flex flex-col">
      <header className="mb-6 shrink-0">
        <h1 className="text-3xl font-extrabold tracking-tight text-white sm:text-4xl bg-clip-text text-transparent bg-gradient-to-r from-indigo-400 to-cyan-400">
          Tutor my <span className="text-indigo-500">Binder</span>
        </h1>
        <p className="mt-1 text-sm text-slate-400">
          {totalItems} cartas disponíveis no acervo
        </p>
      </header>

      {/* Main Container for Datagrid with Sticky Header/Footer */}
      <div className="flex-1 flex flex-col bg-slate-900 rounded-2xl border border-slate-800 shadow-xl overflow-hidden relative">

        {/* Sticky Header / Search */}
        <div className="sticky top-0 z-50 bg-slate-900/95 backdrop-blur-md border-b border-slate-800 p-4 shrink-0">
          <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
            <div className="relative w-full sm:max-w-md group">
              <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-500 group-focus-within:text-indigo-400 transition-colors">
                <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
              </div>
              <input
                type="text"
                className="block w-full pl-10 pr-3 py-2.5 border border-slate-700 rounded-xl leading-5 bg-slate-950 text-slate-300 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm transition-all"
                placeholder="Buscar carta no estoque local..."
                value={searchQuery}
                onChange={(e) => { setSearchQuery(e.target.value); setPage(1); }}
              />
            </div>

            {/* View Toggles */}
            <div className="flex items-center gap-1 bg-slate-950 p-1 rounded-xl border border-slate-700">
              <button
                onClick={() => setView('card')}
                className={`p-2 rounded-lg transition-all ${view === 'card' ? 'bg-indigo-600 text-white shadow' : 'text-slate-400 hover:text-slate-200'}`}
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z"></path></svg>
              </button>
              <button
                onClick={() => setView('table')}
                className={`p-2 rounded-lg transition-all ${view === 'table' ? 'bg-indigo-600 text-white shadow' : 'text-slate-400 hover:text-slate-200'}`}
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16"></path></svg>
              </button>
            </div>
          </div>
        </div>

        {/* Scrollable Content Area */}
        <div className="flex-1 overflow-y-auto p-4 bg-slate-950/50">
          {paginatedItems.length === 0 ? (
            <div className="text-center py-20">
              <div className="text-slate-700 text-6xl mb-4">📭</div>
              <p className="text-slate-400 italic">Nenhum resultado encontrado para sua busca.</p>
            </div>
          ) : view === "card" ? (
            <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-7 gap-4">
              {paginatedItems.map((item) => (
                <div key={item.id} className="bg-slate-900 rounded-xl shadow-sm hover:shadow-2xl transition-all group flex flex-col border border-slate-800 hover:border-indigo-500/50 relative overflow-hidden">
                  <div className="relative bg-slate-950 p-2 rounded-t-xl aspect-[2.5/3.5] flex items-center justify-center">
                    {item.image_url ? (
                      <img src={item.image_url} alt={item.name_en} className="w-full h-full object-contain group-hover:scale-105 transition-transform duration-500" loading="lazy" />
                    ) : (
                      <div className="text-slate-700 text-xs">Sem Foto</div>
                    )}
                    <div className="absolute top-2 right-2 bg-black/80 backdrop-blur-md text-white px-1.5 py-0.5 rounded text-[10px] font-bold border border-slate-700">
                      {item.quantity} un
                    </div>
                  </div>
                  <div className="p-3 flex-1 flex flex-col gap-1">
                    <h3 className="font-bold text-slate-200 text-xs leading-tight line-clamp-1" title={item.name_en}>{item.name_en}</h3>
                    {item.name_pt && item.name_pt !== item.name_en && (
                      <p className="text-[10px] text-slate-500 italic line-clamp-1">{item.name_pt}</p>
                    )}
                    <div className="flex justify-between items-center mt-auto pt-2">
                      <span className="text-[10px] text-slate-500 font-mono uppercase">{item.edition}</span>
                      <span className="text-emerald-400 font-bold text-xs">R$ {item.price.toFixed(2).replace('.', ',')}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="bg-slate-900 rounded-xl border border-slate-800 overflow-hidden">
              <table className="min-w-full divide-y divide-slate-800">
                <thead className="bg-slate-950">
                  <tr>
                    <th className="px-6 py-4 text-left text-[10px] font-bold text-slate-400 uppercase tracking-widest cursor-pointer hover:text-slate-200 transition" onClick={() => toggleSort('name_en')}>
                      Carta {sortBy === 'name_en' && (sortOrder === 'asc' ? '↑' : '↓')}
                    </th>
                    <th className="px-6 py-4 text-left text-[10px] font-bold text-slate-400 uppercase tracking-widest cursor-pointer hover:text-slate-200 transition" onClick={() => toggleSort('edition')}>
                      Edição {sortBy === 'edition' && (sortOrder === 'asc' ? '↑' : '↓')}
                    </th>
                    <th className="px-6 py-4 text-left text-[10px] font-bold text-slate-400 uppercase tracking-widest cursor-pointer hover:text-slate-200 transition" onClick={() => toggleSort('quantity')}>
                      Qtd {sortBy === 'quantity' && (sortOrder === 'asc' ? '↑' : '↓')}
                    </th>
                    <th className="px-6 py-4 text-right text-[10px] font-bold text-slate-400 uppercase tracking-widest cursor-pointer hover:text-slate-200 transition" onClick={() => toggleSort('price')}>
                      Preço {sortBy === 'price' && (sortOrder === 'asc' ? '↑' : '↓')}
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/50">
                  {paginatedItems.map((item) => (
                    <tr key={item.id} className="hover:bg-indigo-900/20 transition group">
                      <td className="px-6 py-4">
                        <div className="font-bold text-slate-200 text-sm">{item.name_en}</div>
                        {item.name_pt && item.name_pt !== item.name_en && (
                          <div className="text-xs text-slate-500 italic">{item.name_pt}</div>
                        )}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-xs text-slate-400 font-mono uppercase">{item.edition}</td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-slate-300">{item.quantity}</td>
                      <td className="px-6 py-4 whitespace-nowrap text-right text-emerald-400 font-bold text-sm">R$ {item.price.toFixed(2).replace('.', ',')}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Sticky Footer / Pagination */}
        {totalPages > 1 && (
          <div className="sticky bottom-0 z-50 bg-slate-900/95 backdrop-blur-md border-t border-slate-800 p-4 shrink-0 flex items-center justify-center gap-4">
            <button
              onClick={() => setPage(1)}
              disabled={currentPage === 1}
              className="p-2 hover:bg-slate-800 rounded-xl text-slate-400 hover:text-slate-200 transition disabled:opacity-30 disabled:hover:bg-transparent"
              title="Primeira Página"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 19l-7-7 7-7m8 14l-7-7 7-7"></path></svg>
            </button>

            <button
              onClick={() => setPage(prev => Math.max(1, prev - 1))}
              disabled={currentPage === 1}
              className="px-4 py-2 hover:bg-slate-800 rounded-xl text-sm font-medium text-slate-300 transition disabled:opacity-30"
            >
              Anterior
            </button>

            <div className="flex items-center gap-2 font-mono text-sm">
              <span className="text-slate-400">Página</span>
              <span className="font-bold text-indigo-400">{currentPage}</span>
              <span className="text-slate-500">de {totalPages}</span>
            </div>

            <button
              onClick={() => setPage(prev => Math.min(totalPages, prev + 1))}
              disabled={currentPage === totalPages}
              className="px-4 py-2 hover:bg-slate-800 rounded-xl text-sm font-medium text-slate-300 transition disabled:opacity-30"
            >
              Próxima
            </button>

            <button
              onClick={() => setPage(totalPages)}
              disabled={currentPage === totalPages}
              className="p-2 hover:bg-slate-800 rounded-xl text-slate-400 hover:text-slate-200 transition disabled:opacity-30 disabled:hover:bg-transparent"
              title="Última Página"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 5l7 7-7 7M5 5l7 7-7 7"></path></svg>
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
