---
title: Google Apps Script Macros And Custom Functions
tags: [programming, reference]
summary: Automating Google Sheets with recorded macros and JavaScript custom functions in Apps Script, including the authorization annotation and the limits on custom functions.
updated: 2027-01-02
sources:
  - data/raw/web/2027-01-02-codelabs-developers-google-com-codelabs-apps-script-fundamen-2c3c4f48.md
---

# Google Apps Script Macros And Custom Functions

Google's codelab describes Apps Script as "a rapid application development platform" for automating, customizing and extending Google Workspace, and says it can save time and effort on onerous or complex work (self-reported, Google Developers codelab). Scripts are written in an in-browser editor, with nothing to install, and run on Google's servers. In Sheets they work through the Spreadsheet service: create or modify spreadsheets, read and update cell data, formulas and formatting, add buttons and menus, import and export data, and control sharing.

The codelab assumes basic JavaScript, basic Sheets and the ability to read A1 notation.

## Macros

A macro is a recorded series of actions in Sheets that can be replayed from a menu item or shortcut key. Recording one writes an Apps Script function.

1. Select **Extensions > Macros > Record Macros** and choose absolute or relative references (the codelab's header-formatting example uses relative).
2. Perform the actions, then click **Save** and name the macro.
3. Run it from **Extensions > Macros > *name***. The first run asks for authorization, which stops that execution, so run it again.

**Extensions > Apps Script** opens the code, in `macros.gs`. The function takes the macro's name and no parameters. The codelab's `Header` macro, which formats and freezes a header row:

```js
/** @OnlyCurrentDoc */
function Header() {
  var spreadsheet = SpreadsheetApp.getActive();
  var sheet = spreadsheet.getActiveSheet();
  sheet.getRange(spreadsheet.getCurrentCell().getRow(), 1, 1, sheet.getMaxColumns()).activate();
  spreadsheet.getActiveRangeList()
    .setBackground('#4c1130')
    .setFontColor('#ffffff')
    .setFontWeight('bold');
  spreadsheet.getActiveSheet().setFrozenRows(1);
};
```

Editing the function changes the macro without re-recording it: replacing `sheet.getMaxColumns()` with `10` limits it to ten columns, and any hex colour can be set, including ones Sheets' default colour menu does not offer.

### `@OnlyCurrentDoc`

Most scripts ask the user for permissions before they run. With the `@OnlyCurrentDoc` comment in the script project, Apps Script asks only for access to the current spreadsheet; without it, it would ask for access to all of the user's spreadsheets. The codelab calls including it best practice when working with a single file. The macro recorder adds it automatically.

## Custom functions

A custom function is written in Apps Script and called from a cell like a built-in such as `SUM`, alone or combined with other functions in a formula. Add a script file in the editor (**Files > Add a file > Script**), write the function and save.

```js
/**
 * Converts US dollars to Swiss francs.
 *
 * @param {number} dollars The total number of dollars.
 * @return {number} swissFrancs The converted total of Swiss francs.
 * @customfunction
 */
function USDTOCHF(dollars) {
  var swissFrancs = dollars * .99;  // fixed example rate
  return swissFrancs;
}
```

Enter `=USDTOCHF(H2)` in a cell and drag the fill handle to apply it down the column. Arguments and return values can be numbers or strings.

The doc comment is JSDoc: `@param` describes each parameter and `@return` the result. Always add `@customfunction`, which makes Sheets autocomplete the function and show its description.

A custom function can also use services such as `UrlFetchApp` and `CacheService`, for example to fetch an exchange rate from a third-party API and cache it. The codelab shows this but leaves those services out of scope.

## Limits on custom functions

| Rule | Detail |
|---|---|
| No user authorization | Do not write custom functions that require it; keep them to tasks such as sample data calculations and text editing |
| Naming | Do not reuse a built-in function's name or end the name with an underscore |
| Arguments | Pass only deterministic values; an argument such as `=RAND()` breaks the function |
| Run time | A function that takes more than 30 seconds errors |

## See Also
- [[Nonprofit Workflow Augmentation]] — related (deciding which repetitive tasks to automate)
- [[Nonprofit Program And Volunteer Management With AI]] — related (programs that start from scattered spreadsheets)
