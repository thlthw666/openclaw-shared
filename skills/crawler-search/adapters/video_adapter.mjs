import { runCmdText, safeJsonParse, normalizeItem, clip } from './common.mjs';

function tryParseYtDlp(url) {
  const raw = runCmdText('yt-dlp', ['-J', '--skip-download', url]);
  const json = safeJsonParse(raw, null);
  if (!json) throw new Error('yt-dlp output is not valid JSON');
  return json;
}

export async function collectWithVideoAdapter({ url }) {
  const info = tryParseYtDlp(url);

  const snippetParts = [
    info.description || '',
    info.uploader ? `Uploader: ${info.uploader}` : '',
    Number.isFinite(info.duration) ? `Duration: ${info.duration}s` : ''
  ].filter(Boolean);

  return [
    normalizeItem(
      {
        title: info.title || url,
        url: info.webpage_url || url,
        snippet: clip(snippetParts.join(' | '), 320),
        content: info.description || '',
        metadata: {
          uploader: info.uploader || null,
          channel: info.channel || null,
          uploadDate: info.upload_date || null,
          duration: info.duration || null,
          viewCount: info.view_count || null,
          likeCount: info.like_count || null
        }
      },
      'video'
    )
  ];
}
