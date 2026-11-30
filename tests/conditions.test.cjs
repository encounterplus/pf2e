const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const root = path.resolve(__dirname, '..');
const groups = {
  'Health & Recovery': new Set([
    'Doomed', 'Drained', 'Dying', 'Persistent Damage', 'Sickened',
    'Unconscious', 'Wounded',
  ]),
  'Actions & Movement': new Set([
    'Encumbered', 'Grabbed', 'Immobilized', 'Paralyzed', 'Petrified', 'Prone',
    'Quickened', 'Restrained', 'Slowed', 'Stunned',
  ]),
  'Senses & Visibility': new Set([
    'Blinded', 'Concealed', 'Dazzled', 'Deafened', 'Hidden', 'Invisible',
    'Observed', 'Undetected', 'Unnoticed',
  ]),
  'Mental & Social': new Set([
    'Confused', 'Controlled', 'Fascinated', 'Fleeing', 'Friendly', 'Frightened',
    'Helpful', 'Hostile', 'Indifferent', 'Unfriendly',
  ]),
  'Penalties & Other': new Set([
    'Broken', 'Clumsy', 'Cursebound', 'Enfeebled', 'Fatigued', 'Off-Guard',
    'Stupefied',
  ]),
};
function readJson(file) {
  const source = fs.readFileSync(file, 'utf8');
  // Encounter+ accepts JSON5-style trailing commas in system definitions;
  // generated compendium records remain strict JSON.
  return JSON.parse(source.replace(/,\s*([}\]])/g, '$1'));
}

test('combat status menu uses canonical StatusEffect records', () => {
  const config = readJson(path.join(root, 'config.json'));
  assert.deepEqual(
    config.statusEffects.menuProvider,
    Object.keys(groups).map((group) => `StatusEffect:${group}`)
  );
});

test('the status-effect editor does not duplicate the built-in description field', () => {
  const form = readJson(path.join(root, 'forms', 'status-effect.json'));
  const fields = form.sections
    .flatMap((section) => section.fields || [])
  const customDescriptionFields = fields.filter((field) => field.attribute === 'descr');

  assert.equal(customDescriptionFields.length, 0);
});
