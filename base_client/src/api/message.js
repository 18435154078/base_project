import request from "@/utils/request";

export function getMessageList(sessionId) {
  return request({
    url: `/api/message/history/${sessionId}`,
  });
}
