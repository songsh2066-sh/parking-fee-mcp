# [셀 8] 주차 요금 계산 MCP 서버 (공공데이터 키가 필요 없어서 호라이즌에 그대로 올릴 수 있어요)
# %%writefile: 이 셀 내용을 server.py 파일로 저장하는 코랩 명령
import math
from fastmcp import FastMCP

mcp = FastMCP("주차 요금 계산 서버")
SOURCE = "주차 요금 계산 MCP 서버"

@mcp.tool()
def estimate_parking_fee(minutes: int, basic_time_min: int, basic_fee_won: int,
                         add_unit_time_min: int = 0, add_unit_fee_won: int = 0,
                         day_ticket_won: int = 0) -> dict:
    '''주차 시간과 주차장 요금표(기본시간, 기본요금, 추가단위시간, 추가단위요금, 1일주차권)로 예상 주차 요금을 계산한다.
    요금표 값은 search_parking 결과에서 가져와 넣는다. 할인·감면은 반영하지 않는다. 주차장을 찾지는 않는다.'''
    # Claude가 넣은 값도 믿지 않고 먼저 검사해요
    if minutes <= 0 or minutes > 60 * 24:
        return {"status": "invalid_input", "message": "주차 시간은 1분~24시간(1440분) 사이로 알려 주세요."}
    if min(basic_time_min, basic_fee_won, add_unit_time_min, add_unit_fee_won, day_ticket_won) < 0:
        return {"status": "invalid_input", "message": "요금표에 음수 값이 있어서 계산할 수 없어요."}

    if basic_fee_won == 0 and add_unit_fee_won == 0:
        fee = 0
    elif minutes <= basic_time_min:
        fee = basic_fee_won
    elif add_unit_time_min == 0:
        return {"status": "invalid_input", "message": "추가 요금 단위 시간이 없어서 기본시간 이후 요금을 계산할 수 없어요."}
    else:
        extra_units = math.ceil((minutes - basic_time_min) / add_unit_time_min)   # math.ceil: 올림
        fee = basic_fee_won + extra_units * add_unit_fee_won

    day_ticket_applied = False
    if day_ticket_won > 0 and fee > day_ticket_won:
        fee, day_ticket_applied = day_ticket_won, True

    return {"status": "success", "minutes": minutes, "estimated_fee_won": fee,
            "day_ticket_applied": day_ticket_applied,
            "note": "요금표로 계산한 예상 금액이에요. 현장 요금, 할인·감면과 다를 수 있어요.",
            "source": SOURCE}

@mcp.tool()
def get_service_status() -> dict:
    '''이 요금 계산 서버가 정상인지 확인한다.'''
    return {"status": "ok", "service": "parking-fee-calculator"}

if __name__ == "__main__":
    mcp.run(show_banner=False)
