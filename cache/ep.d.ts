/*
 * Types of the Encounter+ sheet SDK, ep.js.
 *
 * ep.js is a classic script that sets `window.EP`: a sheet loads it with a `<script>` tag from the
 * app, `/_app/js/ep.js`, and never bundles it. These are global declarations for a sheet's
 * TypeScript: the app writes them to the system's `cache/ep.d.ts`, beside the model's types, and a
 * sheet lists that file in its tsconfig `include`. ep-ui.js and ep-schema.js add nothing a view
 * calls, so they need no types.
 */

/**
 * An entity as it is stored: the app's fields beside the system's `data`. Everything stored is
 * here to read. The model schema decides what can be written, never what can be read, so a key it
 * doesn't declare is still sent, and a write to it is refused.
 */
interface EPEntity<Data = Record<string, any>> {
  id: string
  name: string
  kind: string
  type?: string
  system?: string
  slug?: string
  descr?: string
  notes?: string
  image?: string
  token?: string
  icon?: string
  tags?: string[]
  sources?: unknown[]
  attributes?: Record<string, unknown>
  modifiers?: unknown[]
  /** The id of the entity's combatant. Having one doesn't mean it is in combat. */
  combatantId?: string
  appVersion?: string
  systemVersion?: string
  created?: string
  modified?: string
  data: Data
  [key: string]: unknown
}

/** The model with what the app and the system's transforms compute laid over it: nothing here is stored. */
interface EPEntityView extends EPEntity<any> {
  /** The entity's address, as a link or a copy of it holds it: `/hero/brin`. */
  reference?: string
  /** The name of the module or campaign the entity is in. */
  location?: string
  source?: string
  nameWithSource?: string
  sourceFormatted?: string
  locationFormatted?: string
  footer?: string
}

/** `connecting` until the app has the store subscribed, `disconnected` after a close. */
type EPStatus = 'connecting' | 'connected' | 'disconnected'

/**
 * The store's state at one moment, immutable: `model` is the entity with this view's waiting
 * changes applied, `view` the model with the app's computed values laid over it.
 */
interface EPSnapshot<Data = Record<string, any>> {
  readonly model: EPEntity<Data>
  readonly view: EPEntityView
  /** Batches not yet acknowledged by the app. */
  readonly pending: number
  readonly status: EPStatus
}

/**
 * One operation of a batch; paths are rooted at the entity (`data.weapons[2].broken`). `name` and
 * `notes` take `set` and `test` only.
 */
interface EPOp {
  op: 'set' | 'remove' | 'insert' | 'move' | 'test' | 'embed' | 'increment'
  path: string
  value?: unknown
  index?: number
  ref?: string
  keys?: string[]
}

/**
 * Why a write or a request failed. `code` is one of the app's refusal codes, or one of the SDK's
 * own: `disconnected` and `timeout` mean the app didn't answer, so a write's value goes back but
 * the outcome is unknown, and the next state shows the truth; the SDK never sends a write again.
 * More codes can be added, so treat one you don't know as a refusal.
 */
interface EPIssue {
  message: string
  code?: string
  /** The operation's position in its batch. */
  index?: number
  path?: string
}

/** A failed write: what a write's promise rejects with. */
interface EPError extends Error {
  errors: EPIssue[]
  ops: EPOp[]
}

/** A library entry, as `EP.query` and `EP.pick` give it. */
interface EPEntry {
  id: string
  name: string
  kind: string
  type?: string
  reference: string
  source?: string
  /** The line under the name in the app's library list: the system's `collection.detail` for the kind. */
  detail?: string
  /** An address the page reaches the image at, in the app and in a browser alike. */
  image?: string
  /** A game icon (`gi-…`), else an address like `image`. */
  icon?: string
  tags?: string[]
  /** The entry's own visibility: `gm` hidden from players, `players` shown. Absent when it follows its type and its module or campaign. */
  visibility?: 'gm' | 'players'
  /** The `data.` keys a query asked for, at their paths: `data.weight` is `data.weight` here. */
  data?: Record<string, unknown>
  /** The `view.` keys a query asked for — values the app computes — at their paths: `view.data.evasion` is `view.data.evasion` here. */
  view?: Record<string, unknown>
}

type EPQueryScalar = string | number | boolean

/**
 * Operators on one path, which must all hold: `{ gte: 1, lte: 5 }` is a range. `null`, `''` and
 * `[]` count as no value, and a stored list passes when any item does (`ne`/`nin`: when none is).
 */
interface EPQueryOperators {
  /** Not equal; no value passes. */
  ne?: EPQueryScalar
  /** Equal to none of these; no value passes. */
  nin?: EPQueryScalar[]
  /** Number comparisons; text, booleans and no value never pass. */
  lt?: number
  lte?: number
  gt?: number
  gte?: number
  /** Has a value (`true`) or has none (`false`). */
  exists?: boolean
}

/** What a `where` value may be: a value to equal, a list of values to equal one of, or operators. */
type EPQueryValue = EPQueryScalar | EPQueryScalar[] | EPQueryOperators

interface EPQuery {
  entity: string
  search?: string
  /** Paths (`name`, `type`, `kind`, `source`, `tags`, `data.…`) and what their values must be; every one must hold. */
  where?: Record<string, EPQueryValue>
  /** A path, descending with a `-` prefix. */
  sort?: string
  /**
   * Paths each entry carries: `data.` for stored values, `view.` for what the app computes
   * (`view.data.evasion`). `'list'`, alone or in the list, stands for the
   * paths the system's list of the kind filters, groups and sorts by. `where` and `sort` read
   * stored values only.
   */
  keys?: 'list' | string[]
  ids?: string[]
  offset?: number
  /** 50 when left out, at most 200. */
  limit?: number
}

/** One page of entries, and how many match in all. */
interface EPQueryResult {
  entries: EPEntry[]
  total: number
}

/** The view's environment, from the first state. */
interface EPEnvironment {
  dataURL?: string
  systemURL?: string
  theme?: string
  /** The container's stylesheets; the SDK links them on a sheet's page. */
  styles?: string[]
  [key: string]: unknown
}

/** `error`: a write failed. */
interface EPErrorDetail {
  errors: EPIssue[]
  ops: EPOp[]
}

/**
 * A store of one entity — `EP.entity`. It follows the store contract
 * (`subscribe` calls back at once and after every change), so Svelte reads it as `$hero` and
 * React with `useSyncExternalStore(store.subscribe, () => store.snapshot)`.
 *
 * Events, for what a snapshot can't say: `error` (`EPErrorDetail`) and `deleted`.
 */
interface EPEntityStore<Data = Record<string, any>> extends EventTarget {
  readonly id: string
  readonly snapshot: EPSnapshot<Data>
  readonly model: EPEntity<Data>
  readonly view: EPEntityView
  readonly status: EPStatus
  /** The view's environment, once the store has the entity. */
  readonly env: EPEnvironment | null
  /** Where the view runs, once the store has the entity. */
  readonly client: 'app' | 'browser' | null
  /**
   * Whether this client may change the entity, from the first state — a player's own character,
   * or a guest who may only look. A hint for drawing fields read-only (`field` and `bind` disable
   * their inputs when it is `false`); a write is still checked, and may be refused with
   * `notAllowed` or `unauthenticated`.
   */
  readonly writable: boolean

  /** A value by path: from the model, or from the view with a `view.` prefix. */
  get(path: string): any
  /** A content path (an image, a file) as the page reaches it, like the templates' `resolvePath`. */
  resolvePath<Path extends string | null | undefined>(path: Path): Path

  /** Calls `fn` now and after every change, and follows the entity. Returns the function that stops it. */
  subscribe(fn: (snapshot: EPSnapshot<Data>) => void): () => void
  /**
   * Follows the entity, and resolves once the store has it: at once when the app handed the sheet
   * its first state, else when the subscription answers. A sheet awaits it before mounting. Rejects
   * with an `EPError` when there is no entity to show, or no connection to the app.
   */
  connect(): Promise<this>
  disconnect(): void

  // Writes resolve when the app has applied them and reject with an `EPError` otherwise, and any
  // write can be refused, so listen for `error`: a refused write nobody awaits is reported there
  // alone, without an unhandled rejection. The model schema decides what can be written under
  // `data.…`; beside it only `name` (text, never empty) and `notes` (text) are, with `set`. A
  // write never waits for a connection: without one it is refused with `disconnected`, and
  // `EP.field` and `EP.bind` disable their inputs meanwhile.
  set(path: string, value: unknown): Promise<void>
  remove(path: string): Promise<void>
  insert(path: string, value: unknown, index?: number): Promise<void>
  move(path: string, index: number): Promise<void>
  /**
   * Changes a number by `amount`, negative to lower it. The app applies it to the value it holds,
   * so two views changing it at once both count, and keeps the result within the schema's `min`
   * and `max` rather than refusing it; a missing value counts from 0. Until the app answers, the
   * view shows the sum as it is.
   */
  increment(path: string, amount: number): Promise<void>
  /** Adds a copy of a library entry, with the listed keys of its data, to a list or a reference field. */
  embed(path: string, entry: EPEntry | string, keys?: string[], index?: number): Promise<void>
  /** Changes `data` in one batch: change the copy `fn` gets (or return a new one). */
  update(fn: (data: Data) => Data | void): Promise<void>
  apply(ops: EPOp[]): Promise<void>

  addEventListener(type: 'error', listener: (event: CustomEvent<EPErrorDetail>) => void, options?: boolean | AddEventListenerOptions): void
  addEventListener(type: 'deleted', listener: (event: Event) => void, options?: boolean | AddEventListenerOptions): void
  addEventListener(type: string, listener: EventListenerOrEventListenerObject | null, options?: boolean | AddEventListenerOptions): void
}

/** What `EP.bind` returns. */
interface EPBinding {
  render(): void
  unbind(): void
}

/** What `EP.field` binds: an input and the model path it shows and writes (`data.hp.current`). */
interface EPFieldOptions {
  store: EPEntityStore<any>
  path: string
}

/** What `EP.field` returns; a Svelte action's result. */
interface EPField {
  update(options: EPFieldOptions): void
  destroy(): void
}

/** Lets the user pick library entries in a browser; an empty list when cancelled. */
type EPPicker = (options: { entity: string, multiple: boolean }) => Promise<EPEntry[]>

/** The roll a `/roll/<dice>/<name>/<type>` link stands for. */
interface EPLinkRoll {
  formula: string
  label?: string
  type?: EPRollType
}

/** One of the page's own items in a roll link's menu (`rollItems`). */
interface EPRollItem {
  id: string
  label: string
}

/**
 * One item of a roll link's menu (`EP.rollOptions`). The app's have the `formula` they roll:
 * `'roll'`, the plain roll, then the system's `dice.options` that apply, then in the app's own
 * views the GM's items (`group: 'gm'`): a roll in their `mode`, and `customize`. The page's own items
 * (`rollItems`) have neither.
 */
interface EPRollOption extends EPRollItem {
  formula?: string
  mode?: 'public' | 'private'
  /** Opens the app's advanced roller with the formula; no roll comes back, and no `ep-roll` is sent. */
  customize?: boolean
  group?: string
}

/**
 * The page's own items in a roll link's menu, after the plain roll: `[{ id: 'advantage', label:
 * 'Advantage' }]`. The choice reaches the link as an `ep-roll` event (`EPRollEventDetail`).
 */
type EPRollItems = (link: HTMLAnchorElement, roll: EPLinkRoll) => EPRollItem[] | Promise<EPRollItem[]>

/**
 * The `detail` of the cancelable `ep-roll` event a roll link gets when its menu's item is chosen:
 * a view that rolls the link itself cancels it and rolls `formula`, what the item rolls.
 */
interface EPRollEventDetail extends EPLinkRoll {
  /** The chosen item's id. */
  option: string
  /** The roll mode the item rolls in, when it has one. */
  mode?: 'public' | 'private'
}

/** A game resource of the campaign being played, as the app has it: Daggerheart's Fear. */
interface EPResource {
  id: string
  /** `counter` or `countdown`. */
  type: string
  /** The localized name. */
  label: string
  /** A `gi-` game icon name, or an image's address. */
  icon?: string
  min: number
  /** Absent for a resource without an upper limit. */
  max?: number
  value: number
}

/**
 * The game resources the view may see — `EP.resources`: the players' in a browser, all of them in
 * the app. It follows the store contract, so Svelte reads it as `$resources`; following starts
 * with the first `subscribe`, and the list is empty until the app answers.
 */
interface EPResourceStore {
  readonly list: readonly EPResource[]
  /** The resource with an id, or `undefined` when the view sees none. */
  get(id: string): EPResource | undefined
  /** Calls `fn` with the list now and after every change. Returns the function that stops it. */
  subscribe(fn: (list: readonly EPResource[]) => void): () => void
}

/** What a roll is for. */
type EPRollType = 'attack' | 'damage' | 'heal' | 'check' | 'save'

/** One dice term of a formula: `2d20kh1`, or `1d12[Hope]` with a label. */
interface EPDiceGroup {
  /** The term without its label. */
  formula: string
  /** The label written after the term: `Hope` for `1d12[Hope]`. */
  label?: string
  faces: number
  result: number
  /** Every die thrown; `dropped` is one that doesn't count: kept out, rerolled or a failure. */
  rolls: { value: number, dropped?: boolean }[]
}

/**
 * The outcome the system reads from a roll's labelled dice (its `config.json` `dice.outcomes`):
 * Daggerheart's `{ id: 'hope', label: 'With Hope' }`. Branch on `id`; `label` is localized text.
 */
interface EPRollOutcome {
  id: string
  label: string
  /** The colour the log shows `label` in: `#rrggbb`. */
  color?: string
}

/**
 * A roll as the app rolled it. `dice` has one group per dice term, in the formula's order, so
 * `1d12[Hope]+1d12[Fear]` gives each die a place of its own, found by its label. `detail` is
 * text to show, not to read.
 */
interface EPRoll {
  name?: string
  type?: EPRollType
  formula: string
  result?: number
  detail?: string
  dice: EPDiceGroup[]
  /** The view threw the dice (a `roller`); the app only computed the result from their faces. */
  clientThrown?: boolean
  /** What the system reads from the labelled dice; absent when it declares no outcome for them. */
  outcome?: EPRollOutcome
}

/** Asks the user before a change; true when they take the action. */
type EPConfirmer = (options: { message: string, action: string, destructive: boolean }) => Promise<boolean> | boolean

/**
 * Throws the dice in the view itself — its own 3D dice. Gives one list of faces per dice term of
 * the formula, in its order, each every die thrown for the term in throw order, explosions and
 * rerolls included: `2d20kh1 + 1d6` → `[[4, 17], [3]]`. `null` when cancelled.
 */
type EPRoller = (options: { formula: string, label?: string, type?: EPRollType }) => Promise<number[][] | null>

/** Who a connection signed in as: the answer to `authenticate`, as `GET /api/session` describes it. */
interface EPSession {
  role: 'guest' | 'player' | 'gm' | 'integration'
  permissions: string[]
  name?: string
  player?: { id: string, name: string, color?: string }
}

interface EPSDK {
  /** The protocol version. */
  readonly version: number
  /**
   * Whether the view can reach the app: in its web views, on a page its web server served, or with
   * a configured `server`. Requests from a view that can't are refused with `disconnected`.
   */
  readonly available: boolean
  /**
   * Who a browser's connection signed in as, or `null` for a guest — and in the app's web views,
   * which act for the GM. A browser signs in with `accessToken` (`configure`), else the token the
   * web client stored for this server (`localStorage['encounterplus.accessToken']`), else one
   * passed as `#accessToken=…` in the address.
   */
  readonly session: EPSession | null
  readonly Error: new (errors: EPIssue[], ops?: EPOp[]) => EPError

  /**
   * `server`: the app's web server, for a view served from elsewhere (a dev server). `picker`:
   * what `pick` does in a browser (ep-ui.js sets a search dialog). `confirmer`: what `confirm`
   * does, in the app and in a browser (ep-ui.js sets a dialog). `onRoll`: called with each
   * roll's result in a browser (ep-ui.js shows a banner). `roller`: throws the dice in the view
   * itself, and the app computes the result from their faces. `labels: false`: the view uses
   * neither `t` nor `label`. `accessToken`: what a browser signs in with (see `session`).
   */
  configure(options: { server?: string | null, picker?: EPPicker | null, confirmer?: EPConfirmer | null, onRoll?: ((roll: EPRoll) => void) | null, roller?: EPRoller | null, rollItems?: EPRollItems | null, labels?: boolean, accessToken?: string | null }): void

  /** The entity the view shows — `<html data-entity-id>` or `?id=` — or `null`. */
  readonly entity: EPEntityStore | null

  /**
   * Binds one input to a model path; a Svelte action as it stands:
   * `<input use:EP.field={{ store: hero, path: 'data.hp.current' }}>`. Writes on `change`: a
   * checkbox `true`/`false`, a radio its value when picked, number and range inputs a number, and
   * an emptied input removes the key. An input being edited is left alone until it loses focus; a
   * refused write puts the stored value back.
   */
  field(element: HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement, options: EPFieldOptions): EPField
  /**
   * Binds `data-bind`, `data-text`, `data-count`, `data-bar` elements to a store. With `refresh`, a
   * selector, a change made elsewhere that no bound element shows renders those regions again.
   */
  bind(root: ParentNode, store: EPEntityStore<any>, options?: { refresh?: string }): EPBinding
  /** Renders regions of a server-rendered page again. */
  refresh(selector?: string): Promise<void>

  /**
   * Rolls dice, logged in the shared log unless private: with the configured `roller` the view
   * throws them and the app computes the result; without one, the app's dice roller in the app,
   * and in a browser the app rolls without showing anything. Resolves with the result, after
   * `onRoll` in a browser; with `null` when the user closed the app's roller first or the
   * `roller` was cancelled; rejects when the app could not roll it. `mode` overrides the app's
   * roll mode in its web views; a browser's rolls are always public. A link to
   * `/roll/<dice>/<name>` rolls the same way, without giving a result.
   */
  roll(formula: string, options?: { label?: string, type?: EPRollType, mode?: 'public' | 'private' }): Promise<EPRoll | null>
  /**
   * Changes a game resource of the campaign being played (the system's `config.json`
   * `resources`) by a whole number, kept within its range: `EP.adjustResource('fear', 1)`. Two
   * clients adding at once both count. Resolves with the resource as it is now, or `null` for
   * one the view no longer sees (a countdown that reached 0, in a browser); rejects when
   * there is no such resource — in a browser, none the players see — or no campaign is being
   * played, and with `disconnected` without a connection: it is never sent later.
   */
  adjustResource(id: string, delta: number): Promise<EPResource | null>
  /** The game resources of the campaign being played, live once something subscribes. */
  readonly resources: EPResourceStore
  /**
   * What a roll link's menu offers: the app's items — the plain roll (`id: 'roll'`), the system's
   * options, the GM's in the app — then the page's own (`rollItems`). The plain roll alone when
   * the app doesn't answer. `ep-ui.js` shows them on a right-click or a long press.
   */
  rollOptions(link: HTMLAnchorElement): Promise<EPRollOption[]>
  /**
   * Rolls a roll link as a menu item — one of `rollOptions`, or its id, `'roll'` by default —
   * says. The link first gets a cancelable `ep-roll` event; a view that rolls it itself cancels
   * it. Otherwise an app's item is `EP.roll` of its formula in its mode, and a page item nothing
   * took does nothing. Resolves with the roll, or `null`.
   */
  rollLink(link: HTMLAnchorElement, option?: string | EPRollOption): Promise<EPRoll | null>
  /** Sets a game resource to a whole number, kept within its range; otherwise as `adjustResource`. */
  setResource(id: string, value: number): Promise<EPResource | null>
  /**
   * One page of library entries of a kind (and the kinds extending it), matching `search` and
   * `where`, in name order or by `sort`, with `total` counting every match.
   */
  query(options: EPQuery): Promise<EPQueryResult>
  /**
   * Lets the user pick library entries: native in the app, the configured picker in a browser;
   * rejects in a browser without one.
   */
  pick(options: { entity: string, multiple?: false }): Promise<EPEntry | null>
  pick(options: { entity: string, multiple: true }): Promise<EPEntry[]>

  /**
   * Asks the user before a change they can't take back; true when they take the action. The
   * configured confirmer, in the app and in a browser, else the page's `confirm` (the app's
   * alert, with Cancel and OK). `action` names the button (`OK` by default); `destructive` marks it as
   * one that removes something.
   */
  confirm(message: string, options?: { action?: string, destructive?: boolean }): Promise<boolean>

  /** The system's text for a key; the key before the first state. */
  t(key: string): string
  /** The label of an enum key — `EP.label('Kin', 'elf')`. */
  label(name: string, value: unknown): string

  /** Opens a reference the way a link to it would. */
  open(reference: string): void
}

declare const EP: EPSDK

interface Window {
  EP: EPSDK
}
