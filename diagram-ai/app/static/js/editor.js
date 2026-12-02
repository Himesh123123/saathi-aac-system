(() => {
  const editor = document.querySelector('#source-editor');
  const gutter = document.querySelector('#line-numbers');
  if (!editor || !gutter) return;
  const updateLines = () => { gutter.textContent = Array.from({ length: Math.max(1, editor.value.split('\n').length) }, (_, index) => index + 1).join('\n'); };
  editor.addEventListener('input', updateLines);
  editor.addEventListener('scroll', () => { gutter.scrollTop = editor.scrollTop; });
  window.diagramEditor = { set(value) { editor.value = value; updateLines(); }, value: () => editor.value };
  updateLines();
})();
