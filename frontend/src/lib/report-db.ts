// Bounded IndexedDB access, including upgrades held open by another tab.
export const STORAGE_TIMEOUT_MS = 5_000;
let connection: Promise<IDBDatabase> | null = null;

export function reportDatabase(): Promise<IDBDatabase> {
  if (connection) return connection;
  const opening = new Promise<IDBDatabase>((resolve, reject) => {
    let settled = false;
    const fail = (error: unknown) => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      reject(error);
    };
    const timer = setTimeout(() => fail(new Error("Device storage timed out")), STORAGE_TIMEOUT_MS);
    try {
      const request = indexedDB.open("civicsphere", 2);
      request.onblocked = () => fail(new Error("Device storage upgrade blocked by another tab"));
      request.onerror = () => fail(request.error);
      request.onupgradeneeded = () => {
        if (settled) { request.transaction?.abort(); return; }
        const database = request.result;
        for (const [name, keyPath] of [["ops", "operation_id"], ["receipts", "receipt"], ["photos", "id"]] as const) {
          if (!database.objectStoreNames.contains(name)) database.createObjectStore(name, { keyPath });
        }
      };
      request.onsuccess = () => {
        const database = request.result;
        if (settled) { database.close(); return; }
        settled = true;
        clearTimeout(timer);
        database.onversionchange = () => { database.close(); if (connection === opening) connection = null; };
        database.onclose = () => { if (connection === opening) connection = null; };
        resolve(database);
      };
    } catch (error) { fail(error); }
  });
  connection = opening;
  void opening.catch(() => { if (connection === opening) connection = null; });
  return opening;
}

export async function reportTransaction<T>(stores: string[], mode: IDBTransactionMode, work: (transaction: IDBTransaction) => IDBRequest<T> | void): Promise<T | undefined> {
  const database = await reportDatabase();
  return new Promise((resolve, reject) => {
    const transaction = database.transaction(stores, mode);
    const timer = setTimeout(() => {
      reject(new Error("Device storage transaction timed out"));
      transaction.abort();
    }, STORAGE_TIMEOUT_MS);
    transaction.oncomplete = () => { clearTimeout(timer); resolve(request?.result); };
    transaction.onerror = transaction.onabort = () => { clearTimeout(timer); reject(transaction.error ?? new Error("Device storage transaction failed")); };
    let request: IDBRequest<T> | void;
    try { request = work(transaction); }
    catch (error) { clearTimeout(timer); transaction.abort(); reject(error); }
  });
}