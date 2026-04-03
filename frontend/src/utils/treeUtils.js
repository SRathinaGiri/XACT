// frontend/src/utils/treeUtils.js

/**
 * Builds a hierarchical tree structure from a flat list of worksheets.
 * Each worksheet should have `sheetid` and `parentsheetid`.
 *
 * @param {Array} worksheets - Flat list of worksheet objects from the API.
 * @returns {Array} - A list of root nodes, where each node has id, name, and children properties.
 */
export function buildWorksheetTree(worksheets = []) {
  if (!worksheets || worksheets.length === 0) {
    return [];
  }

  const tree = [];
  const map = {}; // Use map for efficient lookup: sheetid -> treeNode

  // First pass: Create nodes and map them by sheetid
  worksheets.forEach(sheet => {
    map[sheet.sheetid] = {
      id: sheet.sheetid,
      name: sheet.sheetname,
      // Add other sheet properties if needed by the tree node component
      // description: sheet.sheetdesc,
      children: [] // Initialize children array
    };
  });

  // Second pass: Link nodes to their parents
  worksheets.forEach(sheet => {
    const node = map[sheet.sheetid];
    if (sheet.parentsheetid !== 0 && map[sheet.parentsheetid]) {
      // It's a child node, add it to its parent's children array
      map[sheet.parentsheetid].children.push(node);
    } else {
      // It's a root node (or parent doesn't exist), add to the main tree array
      tree.push(node);
    }
  });

  return tree; // Return the array of root nodes
}