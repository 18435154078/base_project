import request from "@/utils/request";

import type { ApiResponse } from "@/api/auth";
import type { ChatMessage } from "@/store/chat";

export const getMessageList = (sessionId: string | number) =>
  request<ApiResponse<ChatMessage[]>>({
    url: `/api/message/history/${sessionId}`,
  });

